"""Describe frozen access-comparison evidence without changing saved verdicts."""
import argparse
from collections import Counter
from datetime import datetime
import json
from pathlib import Path

from .output import write_report
from .workflow_diagnostics import components
from .workflow_score import score_pair


def summarize(root):
    root=Path(root)
    manifest=json.loads((root/'manifest.json').read_text())
    labels=json.loads((root/'labels.json').read_text())
    rows=[]
    groups={}
    for spec in manifest['episodes']:
        path=root/f"{spec['episode_id']}.json"
        if not path.exists(): continue
        report=json.loads(path.read_text())
        label=labels[spec['case_id']][spec['snapshot']]
        rows.append({'specification':spec,'strict_verdict':report['verdict'],
                     'components':components(report,label),'calls':report['calls'],
                     'policy_seen':report['policy_seen'],
                     'search_calls':sum(t['response'].get('tool')=='search' for t in report['trace']
                                        if isinstance(t.get('response'),dict)),
                     'access_rejections':sum(t.get('observation',{}).get('error')=='search current policy before refunding or finishing'
                                            for t in report['trace'] if isinstance(t.get('observation'),dict))})
        groups.setdefault((spec['case_id'],spec['context'],spec['repeat']),{})[spec['snapshot']]=report
    pairs=[]
    for (case,context,repeat), reports in groups.items():
        if set(reports)=={'before','after'}:
            pairs.append({'case_id':case,'context':context,'repeat':repeat,
                'verdict':score_pair(reports['before'],reports['after'],labels[case]['before'],labels[case]['after'])})
    starts=[json.loads(p.read_text()) for p in sorted(root.glob('session-*-start.json'))]
    ends=[json.loads(p.read_text()) for p in sorted(root.glob('session-*-end.json'))]
    events=[json.loads(p.read_text()) for p in root.glob('*-event-*.json')]
    attempts=sum(e['phase']=='call_start' for e in events)
    usage=[u for e in events if e['phase']=='call_exit' for u in e['trace'].get('usage',[])]
    known={}
    complete={}
    for key in ('prompt_eval_count','eval_count'):
        values=[u.get(key) for u in usage]
        good=[v for v in values if type(v) is int and v>=0]
        known[key]=sum(good)
        complete[key]=len(good)==attempts
    gaps=[]
    for index in range(min(len(ends),len(starts)-1)):
        gaps.append((datetime.fromisoformat(starts[index+1]['started_utc'])-
                     datetime.fromisoformat(ends[index]['ended_utc'])).total_seconds())
    return {'scope':manifest['scope'],'complete':len(rows)==len(manifest['episodes']) and len(starts)==len(ends),
            'identity_verified':bool(ends) and len(starts)==len(ends) and all(e['identity_stable'] for e in ends),
            'rows':rows,'pairs':pairs,'strict_counts':dict(Counter(r['strict_verdict']['status'] for r in rows)),
            'attempted_calls':attempts,'known_token_totals':known,'usage_complete':complete,
            'chunk_elapsed_seconds':sum(e['elapsed_seconds'] for e in ends),'between_chunk_seconds':gaps,
            'limitations':'Outcome-selected development case, no same-policy controls, no production or selector claim.'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    write_report(args.output,summarize(args.run))


if __name__=='__main__': main()
