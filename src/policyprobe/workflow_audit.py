"""Inspect completed or interrupted workflow directories without inference."""
import argparse
from collections import Counter
import json
from pathlib import Path
from .output import write_report


def audit(root):
    root=Path(root)
    manifest=json.loads((root/'manifest.json').read_text())
    timing=manifest.get('scope')=='timing probe excluded from study'
    if timing:
        expected=[f'episode-{i}' for i in range(len(manifest['order']))]
    else:
        expected=[e for b in manifest['schedule']['blocks'] for e in b['episode_ids']]
    completed=[]
    starts=exits=usage_records=known_input=known_output=0
    input_records=output_records=0
    errors=Counter()
    for episode in expected:
        path=root/f'{episode}.json'
        if path.exists():
            report=json.loads(path.read_text())
            completed.append(episode)
            if report['status']!='completed':
                errors[report.get('error','unfinished')]+=1
        for event_path in sorted(root.glob(f'{episode}-event-*.json')):
            event=json.loads(event_path.read_text())
            if event['phase']=='call_start':
                starts+=1
            elif event['phase']=='call_exit':
                exits+=1
                # Each local complete call yields at most one usage record.
                usage=event['trace'].get('usage',[])
                usage_records+=bool(usage)
                for record in usage:
                    value=record.get('prompt_eval_count')
                    if type(value) is int and value>=0:
                        known_input+=value
                        input_records+=1
                    value=record.get('eval_count')
                    if type(value) is int and value>=0:
                        known_output+=value
                        output_records+=1
    summary_path=root/'summary.json'
    summary=json.loads(summary_path.read_text()) if summary_path.exists() else None
    return {'scope':manifest['scope'],'expected_episodes':len(expected),
            'saved_episodes':len(completed),'missing_episodes':[e for e in expected if e not in completed],
            'summary_present':summary is not None,
            'identity_verified':summary is not None and summary.get('identity_stable') is True,
            'attempted_calls':starts,'call_exit_records':exits,
            'calls_without_usage':starts-usage_records,
            'known_input_tokens':known_input,'known_output_tokens':known_output,
            'input_usage_complete':input_records==starts,'output_usage_complete':output_records==starts,
            'incomplete_episode_errors':dict(errors),
            'note':'Token totals are known subtotals when usage is missing. Call exit precedes tool execution; a missing episode has no complete ledger evidence.'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    write_report(args.output,audit(args.run))


if __name__=='__main__':
    main()
