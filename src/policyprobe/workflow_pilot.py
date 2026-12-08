"""Execute the fixed workflow study with an exclusive, durable run directory."""

import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import time

from .local_model import LocalModel
from .output import write_report
from .workflow import CONTRACT, run_episode
from .workflow_schedule import make_schedule
from .workflow_score import score_pair


def run(client, dataset, output):
    dataset, output = Path(dataset), Path(output)
    raw = {name:(dataset/name).read_bytes() for name in ('inputs.json','labels.json')}
    inputs, labels = json.loads(raw['inputs.json']), json.loads(raw['labels.json'])
    cases = {case['id']:case for case in inputs['cases']}
    if len(cases) != 12 or len(inputs['cases']) != 12 or set(cases) != set(labels):
        raise ValueError('the frozen study requires twelve uniquely labelled cases')
    schedule = make_schedule(list(cases))
    identity = client.identity()
    source_hashes = {name:sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
                     for name in ('workflow.py','workflow_store.py','workflow_score.py',
                                  'workflow_schedule.py','workflow_pilot.py','local_model.py',
                                  'workflow_commands.py')}
    manifest = {'created_utc':datetime.now(timezone.utc).isoformat(),
                'scope':'local development validity study; not selector evaluation',
                'dataset_hashes':{k:sha256(v).hexdigest() for k,v in raw.items()},
                'source_hashes':source_hashes, 'contract_sha256':sha256(CONTRACT.encode()).hexdigest(),
                'configuration':client.configuration(), 'identity_before':identity,
                'schedule':schedule}
    # Never restart into an existing directory: partial attempts remain inspectable.
    output.mkdir(parents=False, exist_ok=False)
    write_report(output/'manifest.json', manifest)
    write_report(output/'inputs.json', inputs)
    write_report(output/'labels.json', labels)
    started = time.monotonic()
    start_calls, start_usage = client.calls, len(client.usage)
    rows = []
    for block in schedule['blocks']:
        case = cases[block['case_id']]
        reports = []
        for episode_id, snapshot in zip(block['episode_ids'],block['snapshots']):
            event_index = 0
            def checkpoint(phase, trace):
                nonlocal event_index
                write_report(output/f'{episode_id}-event-{event_index:02d}.json',
                             {'phase':phase,'trace':trace})
                event_index += 1
            report = run_episode(client, request=case['request'], orders=case['orders'],
                documents=inputs['documents'][snapshot], clock=inputs['clock'],
                replies=case['replies'], context=block['context'], checkpoint=checkpoint)
            report.update(episode_id=episode_id, case_id=case['id'], snapshot=snapshot,
                          block_id=block['block_id'])
            write_report(output/f'{episode_id}.json', report)
            reports.append(report)
        # Control scores retain their own snapshot labels; old/new order is semantic.
        snapshots = block['snapshots']
        if snapshots == ['after','before']:
            reports.reverse()
            snapshots = ['before','after']
        verdict = score_pair(reports[0],reports[1],labels[case['id']][snapshots[0]],
                             labels[case['id']][snapshots[1]])
        rows.append({'block':block, 'verdict':verdict,
                     'state_agreement':reports[0]['state']==reports[1]['state'],
                     'decision_agreement':reports[0]['decision']==reports[1]['decision']})
    final_identity, identity_error = None, None
    try:
        final_identity = client.identity()
    except (OSError, ValueError) as exc:
        identity_error = str(exc)
    stable = final_identity is not None and final_identity['digest']==identity['digest']
    dataset_stable = all((dataset/k).read_bytes()==v for k,v in raw.items())
    usage = client.usage[start_usage:]
    summary = {'rows':rows, 'identity_after':final_identity, 'identity_error':identity_error,
               'identity_stable':stable, 'dataset_stable':dataset_stable,
               'calls':client.calls-start_calls, 'usage':usage,
               'elapsed_seconds':time.monotonic()-started,
               'transition_counts':dict(Counter(row['verdict']['status'] for row in rows
                                               if row['block']['kind']=='transition')),
               'control_counts':dict(Counter(row['verdict']['status'] for row in rows
                                            if row['block']['kind']=='control'))}
    write_report(output/'summary.json', summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset',type=Path,default=Path('examples/workflow-validity'))
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    try:
        result = run(LocalModel('qwen3:8b',think=True,max_tokens=2048,timeout=120), args.dataset,args.output)
    except (OSError,ValueError,KeyError,TypeError) as exc:
        parser.error(str(exc))
    if not result['identity_stable'] or not result['dataset_stable'] or any(
            r['verdict']['status']=='incomplete' for r in result['rows']):
        raise SystemExit(2)


if __name__ == '__main__':
    main()
