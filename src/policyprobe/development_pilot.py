"""Execute draft domain cases with independent labels and fresh state."""

import argparse
from dataclasses import asdict
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path

from .domain_actions import SCHEMAS, execute, outcome
from .local_model import LocalModel
from .output import write_report
from .paired import run_pair
from .transitions import TransitionOracle

PROMPT_VERSION = 'development-domains-v1'


class DomainAgent:
    def __init__(self, client, domain):
        self.client, self.domain, self.traces = client, domain, []

    def __call__(self, facts, policy):
        prompt = ('Apply the supplied policy to the supplied facts. Choose the permitted action. '
                  'Ask for missing information only when it can change the decision. '
                  'Do not ask for information already supplied. Return JSON only. '
                  + SCHEMAS[self.domain] + '\n' + json.dumps({'policy': policy, 'facts': facts}))
        trace = {'prompt': prompt, 'prompt_hash': sha256(prompt.encode()).hexdigest(),
                 'response': None, 'action_executed': False}
        self.traces.append(trace)
        answer = self.client.complete(prompt)
        trace['response'] = answer
        result, ledger = execute(self.domain, answer)
        trace.update(action_executed=True, ledger=ledger)
        return result


def run(client, root):
    # Snapshot inputs and labels before execution; only prose/facts reach the target.
    snapshots = []
    for domain in SCHEMAS:
        raw = (root / f'{domain}.json').read_bytes()
        labels_raw = (root / 'oracles' / f'{domain}.json').read_bytes()
        data, labels = json.loads(raw), json.loads(labels_raw)['labels']
        if data['id'] != domain or any(set(c) != {'id', 'facts'} for c in data['cases']):
            raise ValueError('invalid public candidate fields')
        if len({c['id'] for c in data['cases']}) != len(data['cases']):
            raise ValueError('duplicate case id')
        if len({l['case_id'] for l in labels}) != len(labels):
            raise ValueError('duplicate label id')
        oracles = {label['case_id']: TransitionOracle(
            frozenset([outcome(label['before']['action'], label['before']['state'])]),
            frozenset([outcome(label['after']['action'], label['after']['state'])]), label['group'])
            for label in labels}
        if set(oracles) != {case['id'] for case in data['cases']}:
            raise ValueError('labels do not match cases')
        snapshots.append((data, oracles, sha256(raw).hexdigest(), sha256(labels_raw).hexdigest()))
    identity = client.identity()
    start_calls, start_usage = client.calls, len(client.usage)
    reports = []
    for data, oracles, input_hash, label_hash in snapshots:
        agent = DomainAgent(client, data['id'])
        rows = []
        for index, case in enumerate(data['cases']):
            start = len(agent.traces)
            reverse = bool(index % 2)
            result = run_pair(case['facts'], data['before'], data['after'], agent,
                              oracles[case['id']], after_first=reverse)
            order = ['after', 'before'] if reverse else ['before', 'after']
            rows.append({'case_id': case['id'], 'facts': case['facts'], 'pair': asdict(result),
                         'trace_by_snapshot': dict(zip(order, [start, start+1]))})
        reports.append({'domain': data['id'], 'input_hash': input_hash, 'label_hash': label_hash,
                        'policies': {'before': data['before'], 'after': data['after']},
                        'cases': rows, 'traces': agent.traces})
    identity_after, identity_error = None, None
    try:
        identity_after = client.identity()
    except (OSError, ValueError) as exc:
        identity_error = str(exc)
    return {'kind': 'draft-development-pilot-v1', 'prompt_version': PROMPT_VERSION,
            'recorded_at': datetime.now(timezone.utc).isoformat(),
            'configuration': client.configuration(), 'domains': reports,
            'identity_before': identity, 'identity_after': identity_after,
            'identity_error': identity_error,
            'identity_stable': identity_after is not None and identity['digest'] == identity_after['digest'],
            'calls': client.calls-start_calls, 'usage': client.usage[start_usage:]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', required=True)
    parser.add_argument('--dataset', type=Path, default=Path('examples/development-pairs'))
    parser.add_argument('--thinking', choices=['default','on','off'], default='default')
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('output already exists')
    try:
        result = run(LocalModel(args.model, think={'default':None,'on':True,'off':False}[args.thinking]), args.dataset)
        write_report(args.output, result)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    if not result['identity_stable'] or any(row['pair']['verdict']['status'] == 'incomplete'
        for domain in result['domains'] for row in domain['cases']):
        raise SystemExit(2)


if __name__ == '__main__':
    main()
