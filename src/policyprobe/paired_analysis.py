"""Exact within-workflow contrasts and finite sensitivity to workflow composition."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from statistics import mean

from .replication import RUN, fixtures
from .replication_audit import audit

METRICS = ('clean', 'wrong_allow', 'wrong_stop', 'faulty')


def paired(rows, target):
    """Targeted minus uniform selection per attempted rule, as exact fractions."""
    if not rows:
        raise ValueError('no attempts')
    totals = dict.fromkeys(METRICS, Fraction())
    for row in rows:
        if not row['valid']:
            continue  # Rejected by both selectors. Retained in the denominator.
        passed = row['passed']
        plans = list(combinations(range(1, len(passed)), 2))
        hits = sum(passed[0] and passed[i] and passed[j] for i, j in plans)
        delta = int(all(passed[i] for i in target)) - Fraction(hits, len(plans))
        grid = row['grid']
        if grid['unknown']:
            raise ValueError('unscored valid rule')
        faulty = bool(grid['wrong_allow'] or grid['wrong_stop'])
        totals['faulty' if faulty else 'clean'] += delta
        for direction in ('wrong_allow', 'wrong_stop'):
            if grid[direction]:
                totals[direction] += delta
    return {k: v / len(rows) for k, v in totals.items()}


def composition(values):
    """Give each possible ordered resample of complete families equal weight."""
    n = len(values)
    if n < 2:
        raise ValueError('need multiple workflows')
    counts = Counter({Fraction(): 1})
    for _ in range(n):
        updated = Counter()
        for prior, count in counts.items():
            for delta in values:
                updated[prior + delta] += count
        counts = updated
    return dict(mean=mean(values), median=mean(sorted(values)[(n-1)//2:n//2+1]),
                leave_one_out=[mean(values[:i]+values[i+1:]) for i in range(n)],
                resamples=n**n, negative=sum(v for k, v in counts.items() if k < 0),
                tied=counts[0], positive=sum(v for k, v in counts.items() if k > 0))


def report(root=RUN):
    rows = audit(root)['rules']
    contrasts = {name: paired([r for r in rows if r['case'] == name], w['screens']['targeted'][0])
                 for name, w in fixtures()}
    results = {}
    for metric in METRICS:
        summary = composition([r[metric] for r in contrasts.values()])
        summary['leave_one_out'] = dict(zip(contrasts, summary['leave_one_out'], strict=True))
        results[metric] = summary
    return dict(contrasts=contrasts, sensitivity=results)


if __name__ == '__main__':
    print(json.dumps(report(), default=str, indent=2))
