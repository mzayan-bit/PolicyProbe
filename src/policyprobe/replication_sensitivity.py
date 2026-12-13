"""Post hoc sensitivity to sharing a randomly selected label pair within each family."""
from collections import Counter
from itertools import combinations
import json
from math import prod

from .replication import RUN, fixtures, ORACLE
from .replication_audit import audit


def outcomes(rules, w, name, balanced):
    hist = Counter()
    labels = [ORACLE[name](*s.values()) for s in w['examples']]
    for a, b in combinations(range(1, 6), 2):
        if balanced and labels[a] == labels[b]:
            continue
        accepted = [r for r in rules if all(r['passed'][i] for i in (0, a, b))]
        clean = sum(not any(r['grid'].values()) for r in accepted)
        hist[clean, len(accepted)-clean] += 1
    return hist


def combine(groups):
    counts = Counter({(0, 0): 1})
    for hist in groups:
        new = Counter()
        for (a,b), x in counts.items():
            for (c,d), y in hist.items():
                new[a+c,b+d] += x*y
        counts = new
    total = prod(sum(g.values()) for g in groups)
    if sum(counts.values()) != total or total == 0:
        raise ValueError('invalid combination counts')
    return dict(selections=total, distribution=[
        dict(clean=c, faulty=f, count=n, probability=n/total)
        for (c,f), n in sorted(counts.items())],
        expected_faulty=sum(f*n for (_, f), n in counts.items())/total)


def sensitivity(root=RUN):
    rules = audit(root)['rules']
    result = {}
    for balanced in (False, True):
        groups = [outcomes([r for r in rules if r['case'] == name], w, name, balanced)
                  for name, w in fixtures()]
        result['balanced' if balanced else 'uniform'] = combine(groups)
    return result


if __name__ == '__main__':
    print(json.dumps(sensitivity(), indent=2))
