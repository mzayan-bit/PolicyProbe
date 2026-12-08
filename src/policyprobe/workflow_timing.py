"""Four predeclared episodes for runtime estimation; not study evidence."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from .local_model import LocalModel
from .output import write_report
from .workflow import run_episode
from .workflow_score import score_episode


def run(client, output, dataset=Path('examples/workflow-validity')):
    raw = {n:(dataset/n).read_bytes() for n in ('inputs.json','labels.json')}
    inputs, labels = json.loads(raw['inputs.json']), json.loads(raw['labels.json'])
    case = next(c for c in inputs['cases'] if c['id']=='new-day-15')
    identity = client.identity()
    output.mkdir(exist_ok=False)
    manifest = {'scope':'timing probe excluded from study', 'created_utc':datetime.now(timezone.utc).isoformat(),
                'identity_before':identity,'configuration':client.configuration(),
                'input_hashes':{n:sha256(v).hexdigest() for n,v in raw.items()},
                'source_hashes':{p.name:sha256(p.read_bytes()).hexdigest()
                                 for p in Path(__file__).parent.glob('workflow*.py')},
                'case_id':case['id'],'order':[['full','before'],['full','after'],
                                            ['retrieval','before'],['retrieval','after']]}
    write_report(output/'manifest.json', manifest)
    start_calls, start_usage = client.calls, len(client.usage)
    rows=[]
    for i,(context,snapshot) in enumerate(manifest['order']):
        events=[]
        def checkpoint(phase,trace):
            write_report(output/f'episode-{i}-event-{len(events):02d}.json',{'phase':phase,'trace':trace})
            events.append(phase)
        report=run_episode(client,request=case['request'],orders=case['orders'],
            documents=inputs['documents'][snapshot],clock=inputs['clock'],replies=case['replies'],
            context=context,checkpoint=checkpoint)
        report.update(snapshot=snapshot,verdict=score_episode(report,labels[case['id']][snapshot]))
        write_report(output/f'episode-{i}.json', report)
        rows.append(report)
        print(json.dumps({'episode':i,'calls':report['calls'],'seconds':report['elapsed_seconds'],
                          'verdict':report['verdict']}),flush=True)
    final_identity=client.identity()
    calls=client.calls-start_calls
    seconds=sum(r['elapsed_seconds'] for r in rows)
    result={'identity_after':final_identity,'identity_stable':identity['digest']==final_identity['digest'],
            'calls':calls,'usage':client.usage[start_usage:],'seconds':seconds,
            'projected_study_seconds':seconds/4*192,
            'eight_decision_projection_seconds':seconds/calls*1536 if calls else None}
    write_report(output/'summary.json',result)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    run(LocalModel('qwen3:8b',think=True,max_tokens=2048,timeout=120),args.output)


if __name__=='__main__':
    main()
