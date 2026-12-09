"""Exclusive, append-only workflow chunks; interrupted attempts are never replayed."""
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
from hashlib import sha256
import json
from pathlib import Path
import time

from .output import write_report
from .workflow import run_episode
from .workflow_score import score_episode


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def source_hashes():
    root=Path(__file__).parent
    names=['workflow_chunks.py','workflow.py','workflow_commands.py','workflow_store.py',
           'workflow_score.py','local_model.py','output.py']
    return {name:digest(root/name) for name in names}


@contextmanager
def locked(root):
    with (root/'lock').open('a') as handle:
        try:
            fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise ValueError('another chunk is running') from exc
        try:
            yield
        finally:
            fcntl.flock(handle,fcntl.LOCK_UN)


def initialize(root, client, dataset, episodes):
    root,dataset=Path(root),Path(dataset)
    ids=[e['episode_id'] for e in episodes]
    if not ids or len(ids)!=len(set(ids)) or any(not isinstance(i,str) or not i.isalnum() for i in ids):
        raise ValueError('episode ids must be unique nonempty alphanumeric strings')
    inputs=json.loads((dataset/'inputs.json').read_text())
    labels=json.loads((dataset/'labels.json').read_text())
    cases={c['id'] for c in inputs['cases']}
    for e in episodes:
        if e['case_id'] not in cases or e['snapshot'] not in ('before','after') or e['context'] not in ('full','retrieval'):
            raise ValueError('invalid episode specification')
    identity=client.identity()
    root.mkdir(exist_ok=False)
    write_report(root/'inputs.json',inputs)
    write_report(root/'labels.json',labels)
    manifest={'created_utc':now(),'scope':'policy access development comparison',
              'episodes':episodes,'configuration':client.configuration(),'identity':identity,
              'policy_access':'required','source_hashes':source_hashes(),
              'data_hashes':{n:digest(root/n) for n in ('inputs.json','labels.json')}}
    write_report(root/'manifest.json',manifest)
    write_report(root/'manifest-digest.json',{'sha256':digest(root/'manifest.json')})


def run_chunk(root,client,limit):
    if type(limit) is not int or limit<1:
        raise ValueError('chunk limit must be positive')
    root=Path(root)
    with locked(root):
        manifest=json.loads((root/'manifest.json').read_text())
        if digest(root/'manifest.json')!=json.loads((root/'manifest-digest.json').read_text())['sha256']:
            raise ValueError('manifest changed')
        if manifest['source_hashes']!=source_hashes() or manifest['configuration']!=client.configuration():
            raise ValueError('source or configuration changed')
        if any(digest(root/n)!=h for n,h in manifest['data_hashes'].items()):
            raise ValueError('frozen data changed')
        sessions=sorted(root.glob('session-*-start.json'))
        for path in sessions:
            end=path.with_name(path.name.replace('-start','-end'))
            if not end.exists() or not json.loads(end.read_text())['identity_stable']:
                raise ValueError('previous session interrupted or unverified; manual audit required')
        # Validate every existing episode against its publication record.
        pending=[]
        seen_pending=False
        for e in manifest['episodes']:
            output=root/f"{e['episode_id']}.json"
            marker=root/f"{e['episode_id']}-done.json"
            if marker.exists():
                if seen_pending or digest(output)!=json.loads(marker.read_text())['sha256']:
                    raise ValueError('saved episode changed or schedule order violated')
            else:
                seen_pending=True
                if output.exists() or list(root.glob(f"{e['episode_id']}-event-*.json")):
                    raise ValueError('partial episode requires manual audit; will not replay')
                pending.append(e)
        if not pending:
            return {'completed':0,'remaining':0}
        identity=client.identity()
        if identity['digest']!=manifest['identity']['digest']:
            raise ValueError('model identity changed')
        session=f'session-{len(sessions):03d}'
        write_report(root/f'{session}-start.json',{'started_utc':now(),'identity':identity,
                     'episodes':[e['episode_id'] for e in pending[:limit]]})
        inputs=json.loads((root/'inputs.json').read_text())
        labels=json.loads((root/'labels.json').read_text())
        cases={c['id']:c for c in inputs['cases']}
        calls,usage=client.calls,len(client.usage)
        started=time.monotonic()
        for e in pending[:limit]:
            case=cases[e['case_id']]
            index=0
            def checkpoint(phase,trace):
                nonlocal index
                write_report(root/f"{e['episode_id']}-event-{index:02d}.json",{'phase':phase,'trace':trace})
                index+=1
            report=run_episode(client,request=case['request'],orders=case['orders'],
                 documents=inputs['documents'][e['snapshot']],clock=inputs['clock'],replies=case['replies'],
                 context=e['context'],policy_access='required',checkpoint=checkpoint)
            report.update(specification=e,session=session,verdict=score_episode(report,labels[e['case_id']][e['snapshot']]))
            path=root/f"{e['episode_id']}.json"
            write_report(path,report)
            write_report(root/f"{e['episode_id']}-done.json",{'sha256':digest(path)})
            print(json.dumps({'episode':e['episode_id'],'calls':report['calls'],'verdict':report['verdict']}),flush=True)
        final,error=None,None
        try:
            final=client.identity()
        except (OSError,ValueError) as exc:
            error=str(exc)
        count=min(limit,len(pending))
        result={'ended_utc':now(),'identity_after':final,'identity_error':error,
                'identity_stable':final is not None and final['digest']==identity['digest'],
                'completed':count,'remaining':len(pending)-count,'calls':client.calls-calls,
                'usage':client.usage[usage:],'elapsed_seconds':time.monotonic()-started}
        write_report(root/f'{session}-end.json',result)
        return result
