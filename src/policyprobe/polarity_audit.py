"""Rebuild the crossover decisions, including links to earlier same-prompt answers."""
import argparse
import json
from pathlib import Path

from .action_control_audit import require_equal
from .polarity import OUT, analyze, decision, read, setup
from .reuse_cost import costs
from .structures_audit import replay, verify_calls


def audit(root=OUT):
    config = setup()
    require_equal(read(root/'manifest.json'),config,'manifest')
    original = {(t['model'],t['case'],t['state']):t for t in replay()[0] if not t['reverse']}
    calls = verify_calls(root,config,config['identities'],lambda t,r:decision(r,t['question']))
    rows, records = [], []
    for t,r,answer in calls:
        first = original[t['model'],t['case'],t['state']]
        if first['answer'] is None:
            raise ValueError('missing paired control')
        if t['question']=='allow':
            require_equal(t['prompt'],first['prompt'],'control prompt')
        rows.append(dict(t,answer=answer,previous=first['answer'],reasons=first['reasons'],
                         label=first['label']))
        records.append(r)
    result = analyze(rows)
    result['cost'] = costs(records)
    result['switches'] = {}
    for model in result['by_model']:
        pairs = {}
        for r in rows:
            if r['model']==model:
                pairs.setdefault((r['case'],r['state']),{})[r['question']] = r['answer']
        valid = [x for x in pairs.values() if None not in x.values()]
        result['switches'][model] = dict(
            valid=len(valid),
            to_approval=sum(not p['allow'] and p['deny'] for p in valid),
            to_denial=sum(p['allow'] and not p['deny'] for p in valid))
    result['by_case'] = {case:analyze_case(rows,case) for case in sorted({r['case'] for r in rows})}
    return result


def analyze_case(rows, case):
    from .polarity import split
    return {q:split([r for r in rows if r['case']==case and r['question']==q])
            for q in ('allow','deny')}


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('root',type=Path,nargs='?',default=OUT)
    print(json.dumps(audit(parser.parse_args().root),indent=2))
