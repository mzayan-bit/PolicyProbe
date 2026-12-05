"""Descriptive summaries for draft domain runs; no defect-cluster claims."""

import argparse
from collections import Counter
import json
from pathlib import Path
from .output import write_report


def summarize(report):
    domains = []
    all_executions = []
    for domain in report['domains']:
        rows = domain['cases']
        executions = [row['pair'][side] for row in rows for side in ('before','after')]
        all_executions.extend(executions)
        groups = {}
        for row in rows:
            verdict = row['pair']['verdict']
            groups.setdefault(verdict['expected_group'], Counter())[verdict['status']] += 1
        domains.append({'domain': domain['domain'], 'cases': len(rows),
                        'status_counts': dict(Counter(r['pair']['verdict']['status'] for r in rows)),
                        'group_counts': {k:dict(v) for k,v in groups.items()},
                        'error_counts': dict(Counter(e['error'] for e in executions if e['error'] is not None)),
                        'executed_actions': dict(Counter(t['response']['action'] for t in domain['traces']
                                                         if t['action_executed']))})
    usage = {}
    for key in ('prompt_eval_count','eval_count'):
        counts = [row[key] for row in report['usage'] if type(row.get(key)) is int and row[key] >= 0]
        usage[key] = {'known_total':sum(counts),'missing_calls':report['calls']-len(counts)}
    return {'scope':'single-pass development evidence; cases are not distinct defect mechanisms',
            'model':report['configuration']['model'], 'identity_stable':report['identity_stable'],
            'domains':domains,'calls':report['calls'],'token_usage':usage,
            'execution_seconds':sum(e['elapsed_seconds'] for e in all_executions),
            'incomplete_executions':sum(e['outcome'] is None for e in all_executions)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report',type=Path)
    parser.add_argument('--output',required=True,type=Path)
    args = parser.parse_args()
    try:
        write_report(args.output,summarize(json.loads(args.report.read_text())))
    except (OSError,ValueError,KeyError,TypeError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
