"""Post hoc comparison of equal-size suites on saved numeric predicates."""
from itertools import combinations, product
import json
from math import comb

from .dependencies import evaluate
from .masking import CHECKS, DATA, RUN, read
from .masking_audit import verified


def design(name):
    w = read(DATA)[name]
    fields = w['fields']
    near = list(product((0, 1), repeat=3))
    # For AND, vary one already-satisfied condition. For OR, strengthen
    # one qualifying condition while keeping the other routes disabled.
    target = 2 if w['labels'][0] == '1' else 3
    extra = [tuple(target if i == j else 0 for i in range(3)) for j in range(3)]
    pool = near+extra
    held = [v for v in product(range(4), repeat=3) if v not in pool]
    def lookup(t):
        return {k:options[n] for (k,options),n in zip(fields.items(), t, strict=True)}
    return list(map(lookup,pool)),list(map(lookup,held))


def assess(row):
    name = row['case']
    pool, held = design(name)
    def correct(s):
        return evaluate(row['result'], s) is CHECKS[name](*s.values())
    valid = 'result' in row
    passed = [valid and correct(s) for s in pool]
    failures = [s for s in held if valid and not correct(s)]
    # Always include the starting case and sample seven more from the pool.
    random_hits = sum(all(passed[i] for i in indices) for indices in combinations(range(1,11),7))
    selections = dict(near=int(all(passed[:8])),
                      interior=int(all(passed[i] for i in (0,1,2,4,7,8,9,10))),
                      random=passed[0]*random_hits/comb(10,7))
    return dict(case=name, model=row['model'], kind=row['kind'], valid=valid,
                wrong_held=len(failures) if valid else None,
                witness=failures[0] if failures else None, acceptance=selections,
                extra_passed=passed[8:] if valid else None)


def analyze(root=RUN):
    rows = [assess(row) for row in verified(root) if row['kind'] != 'fresh']
    stats = {}
    for k in ('near','interior','random'):
        stats[k] = dict(
            clean=sum(r['acceptance'][k] for r in rows if r['wrong_held']==0),
            faulty=sum(r['acceptance'][k] for r in rows if r['wrong_held']))
    return dict(summary=stats, rules=rows)


if __name__ == '__main__':
    print(json.dumps(analyze(), indent=2))
