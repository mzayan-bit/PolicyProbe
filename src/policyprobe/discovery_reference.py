"""Finite-pool random discovery reference, conditional on observed verdicts."""

import argparse
import json
from math import comb
from pathlib import Path
from .output import write_report


def chance(size, failures, budget):
    if any(type(x) is not int for x in (size, failures, budget)) or not (0 <= failures <= size and 0 <= budget <= size):
        raise ValueError('invalid finite-pool counts')
    if budget == 0 or failures == 0:
        return 0.0
    return 1.0 - (comb(size-failures, budget) if budget <= size-failures else 0) / comb(size,budget)


def reference(report):
    rows = []
    for domain in report['domains']:
        statuses = [case['pair']['verdict']['status'] for case in domain['cases']]
        size = len(statuses)
        failures = statuses.count('introduced_failure')
        incomplete = statuses.count('incomplete')
        rows.append({'domain':domain['domain'],'pool_size':size,
                     'observed_introduced_failures':failures,'incomplete_cases':incomplete,
                     'budgets':[{'paired_tests':k,'fresh_model_executions':2*k,
                                 'discovery_lower':chance(size,failures,k),
                                 'discovery_upper':chance(size,failures+incomplete,k)}
                                for k in (1,2,3,5,10) if k <= size]})
    return {'scope':'analytic random ordering over fixed observed cases; not prospective or stochastic evaluation',
            'bounds':'incomplete cases treated as all nonfailures or all introduced failures; not confidence intervals',
            'domains':rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report',type=Path)
    parser.add_argument('--output',required=True,type=Path)
    args = parser.parse_args()
    try:
        write_report(args.output,reference(json.loads(args.report.read_text())))
    except (ValueError,OSError,KeyError,TypeError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
