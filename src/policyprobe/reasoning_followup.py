"""Frozen outcome-selected diagnostic; not held-out evaluation."""

import argparse
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path

from .development_pilot import DomainAgent
from .domain_actions import outcome
from .local_model import LocalModel
from .output import write_report
from .paired import run_pair
from .transitions import TransitionOracle

CASES = {
    'grandfathered-returns': ['01','04','08','10'],
    'cancellation-refunds': ['01','03','04','05','06','09'],
}


def run(client, root):
    identity = client.identity()
    start_calls, start_usage = client.calls, len(client.usage)
    snapshots = []
    for domain, suffixes in CASES.items():
        raw = (root/f'{domain}.json').read_bytes()
        label_raw = (root/'oracles'/f'{domain}.json').read_bytes()
        data = json.loads(raw)
        labels = {x['case_id']:x for x in json.loads(label_raw)['labels']}
        cases = {x['id']:x for x in data['cases']}
        for suffix in suffixes:
            cid = f'{domain}-{suffix}'
            label = labels[cid]
            oracle = TransitionOracle(
                frozenset([outcome(label['before']['action'],label['before']['state'])]),
                frozenset([outcome(label['after']['action'],label['after']['state'])]),label['group'])
            snapshots.append((domain,data,cases[cid],oracle,sha256(raw).hexdigest(),sha256(label_raw).hexdigest()))
    rows = []
    for repeat in range(2):
        for domain,data,case,oracle,input_hash,label_hash in snapshots:
            agent = DomainAgent(client,domain)
            pair = run_pair(case['facts'],data['before'],data['after'],agent,oracle,after_first=bool(repeat))
            rows.append({'domain':domain,'case_id':case['id'],'repeat':repeat,
                         'input_hash':input_hash,'label_hash':label_hash,
                         'execution_order':['after','before'] if repeat else ['before','after'],
                         'pair':asdict(pair),'traces':agent.traces})
    final_identity, error = None, None
    try:
        final_identity = client.identity()
    except (OSError,ValueError) as exc:
        error = str(exc)
    return {'scope':'outcome-selected diagnostic with increased reasoning budget',
            'configuration':client.configuration(),'rows':rows,
            'identity_before':identity,'identity_after':final_identity,'identity_error':error,
            'identity_stable':final_identity is not None and identity['digest']==final_identity['digest'],
            'calls':client.calls-start_calls,'usage':client.usage[start_usage:]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model',default='qwen3:8b')
    parser.add_argument('--dataset',type=Path,default=Path('examples/development-pairs'))
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    if args.output.exists(): parser.error('output already exists')
    try:
        result = run(LocalModel(args.model,think=True,max_tokens=2048,timeout=120),args.dataset)
        write_report(args.output,result)
    except (OSError,ValueError,KeyError,TypeError) as exc:
        parser.error(str(exc))
    if not result['identity_stable'] or any(r['pair']['verdict']['status']=='incomplete' for r in result['rows']):
        raise SystemExit(2)


if __name__ == '__main__':
    main()
