"""Describe matched model runs while retaining invalid responses and costs."""

import argparse
from collections import Counter
import json
from pathlib import Path

from .output import write_report
from .pilot_summary import summarize


def compare_targets(reports):
    if len(reports) < 2:
        raise ValueError('at least two target reports are required')
    reference = reports[0]
    for report in reports:
        if report.get('model_identity_stable') is not True:
            raise ValueError('unverified model identity')
        for key in ('policies', 'schedule', 'controls_enabled'):
            if report[key] != reference[key]:
                raise ValueError(f'unmatched {key}')
        for key in ('prompt_version', 'schedule_version'):
            if report['provenance'][key] != reference['provenance'][key]:
                raise ValueError(f'unmatched {key}')
        def settings(row):
            return {k: v for k, v in row['provenance']['client_configuration'].items()
                    if k != 'model'}
        if settings(report) != settings(reference):
            raise ValueError('unmatched inference settings')
        def inputs(row):
            return [(x['case_id'], x['repeat'], x['customer'])
                    for x in row['pairs'] + row['controls']]
        if inputs(report) != inputs(reference):
            raise ValueError('unmatched inputs')
    rows = []
    for report in reports:
        errors = Counter(execution['error'] for row in report['pairs'] + report['controls']
                         for execution in (row['pair']['before'], row['pair']['after'])
                         if execution['error'] is not None)
        responses = Counter(json.dumps(t['response'], sort_keys=True) for t in report['traces'])
        rows.append({'model': report['model'], 'identity': report['model_identity_before'],
                     'summary': summarize(report), 'response_counts': dict(responses),
                     'execution_error_counts': dict(errors),
                     'rejected_response_count': sum(t['response'] is not None and not t['action_executed']
                                                    for t in report['traces'])})
    return {'scope': 'descriptive model comparison; not an isolated capacity effect or selector evaluation',
            'targets': rows, 'policy_calls': sum(r['calls'] for r in reports)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reports', nargs='+', type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    try:
        result = compare_targets([json.loads(p.read_text()) for p in args.reports])
        write_report(args.output, result)
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
