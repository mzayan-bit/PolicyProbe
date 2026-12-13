"""Repeat direct decisions on two additional checkpoints."""
import argparse
from pathlib import Path
import time
from urllib.request import Request, build_opener, ProxyHandler
import json

from .action_control_audit import require_equal
from .masking_audit import fresh_scores
from .local_model import NoRedirect
from .masking import MODELS, RUN, body, client, decode, digest, fixtures, read, spec, write_report
from .reuse_cost import costs

OUTPUT = Path('results/direct-2026-12-13')
CHECKPOINTS = ('qwen2.5:1.5b', 'qwen2.5:3b')


def setup():
    original = read(RUN/'manifest.json')
    require_equal(original, dict(spec(), identities=original['identities']), 'prior study')
    tasks = [dict(t,model=CHECKPOINTS[MODELS.index(t['model'])])
             for t in original['plan'] if t['kind'] == 'fresh']
    files = [Path('docs/direct.md'), RUN/'manifest.json',
             Path('src/policyprobe/masking_audit.py'), Path('src/policyprobe/direct.py')]
    return dict(plan=tasks, hashes={str(p):digest(p) for p in files},
                configs=[client(m).configuration() for m in CHECKPOINTS])


def identities():
    return {m:client(m).identity() for m in CHECKPOINTS}


def interpret(task, w, row):
    if row.get('done') is not True or row.get('reason') == 'length':
        raise ValueError('incomplete')
    return decode(task,w,row['content'])


def collect(root):
    config = setup()
    ids = identities()
    root.mkdir(parents=True, exist_ok=False)
    write_report(root/'manifest.json',dict(config, identities=ids))
    hashes, cases = [], dict(fixtures())
    opener = build_opener(ProxyHandler({}), NoRedirect())
    for i, t in enumerate(config['plan']):
        model = client(t['model'])
        if model.identity() != ids[model.model]:
            raise ValueError('identity drift')
        w = cases[t['case']]
        request = body(t,w)
        write_report(root/f'{i:02}-start.json',request)
        req = Request(model.endpoint+'/api/chat',data=json.dumps(request).encode(),
                      headers={'Content-Type':'application/json'})
        r = dict(t,usage=[])
        start = time.monotonic()
        try:
            with opener.open(req,timeout=model.timeout) as resp:
                data = json.load(resp)
            r['usage'] = [{k:data.get(k) for k in
                           ('model','prompt_eval_count','eval_count','total_duration')}]
            r.update(reason=data.get('done_reason'),done=data.get('done'))
            r['content'] = data['message']['content']
            r['result'] = interpret(t,w,r)
        except (ValueError, TypeError, OSError, KeyError, AttributeError) as exc:
            r['error'] = str(exc)
        r['seconds'] = time.monotonic()-start
        path = root/f'{i:02}.json'
        write_report(path,r)
        hashes.append(digest(path))
        print(i,round(r['seconds'],2),r.get('error'),flush=True)
    after = identities()
    write_report(root/'end.json',dict(identities=after,digests=hashes))
    require_equal(after,ids,'model')


def contrast(groups):
    scores = fresh_scores(groups)
    scores['difference'] = scores['overlap']['correct']-scores['isolated']['correct']
    return scores


def audit(root=OUTPUT):
    config = setup()
    saved = read(root/'manifest.json')
    ids = saved['identities']
    if set(ids)!=set(CHECKPOINTS) or any(ids[m]['name']!=m or not ids[m]['digest'] for m in ids):
        raise ValueError('model')
    require_equal(saved,dict(config,identities=ids),'manifest')
    paths = [root/f'{i:02}.json' for i in range(len(config['plan']))]
    if len(list(root.glob('[0-9]*.json'))) != 2*len(paths):
        raise ValueError('call count')
    require_equal(read(root/'end.json'), dict(identities=ids,digests=[digest(p) for p in paths]),'end')
    cases, records = dict(fixtures()), []
    for i,(t,path) in enumerate(zip(config['plan'],paths,strict=True)):
        r = read(path)
        w = cases[t['case']]
        require_equal(read(root/f'{i:02}-start.json'),body(t,w),'request')
        require_equal({k:r[k] for k in t},t,'task')
        if not 0 <= r['seconds'] < float('inf') or len(r['usage']) > 1:
            raise ValueError('cost')
        for u in r['usage']:
            require_equal(u['model'],t['model'],'model')
            for k in ('prompt_eval_count','eval_count','total_duration'):
                if u.get(k) is not None and (type(u[k]) is not int or u[k]<0):
                    raise ValueError('usage')
        try:
            result = interpret(t,w,r)
        except (ValueError, TypeError, KeyError, AttributeError):
            if 'result' in r or not r.get('error'):
                raise ValueError('invalid error record')
        else:
            if 'error' in r:
                raise ValueError('conflicting answer')
            require_equal(r['result'],result,'response')
        records.append(r)
    rows = []
    for name, w in cases.items():
        for m in CHECKPOINTS:
            group = sorted([r for r in records if r['model']==m and r['case']==name],
                           key=lambda r:r['mask'])
            if [r['mask'] for r in group] != list(range(8)):
                raise ValueError('unmatched group')
            rows.append(dict(case=name, model=m, labels=w['labels'],
                             predictions=[r.get('result') for r in group]))
    return dict(overall=contrast(rows),cost=costs(records),responses=rows,
                models={m:contrast([r for r in rows if r['model']==m]) for m in CHECKPOINTS},
                cases={c:contrast([r for r in rows if r['case']==c]) for c in cases},
                omit={c:contrast([r for r in rows if r['case']!=c])['difference'] for c in cases})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root',type=Path,nargs='?',default=OUTPUT)
    parser.add_argument('--collect',action='store_true')
    args = parser.parse_args()
    if args.collect:
        collect(args.root)
    else:
        print(json.dumps(audit(args.root),indent=2))
