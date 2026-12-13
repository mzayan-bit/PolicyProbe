"""Descriptive truth-table diagnostics for the two direct-decision batches."""
import json

from .direct import audit as direct
from .masking_audit import audit as initial, fresh_scores


def pattern(row):
    p, y = row['predictions'], row['labels']
    if any(v is None for v in p):
        return 'incomplete'
    if p == y:
        return 'exact'
    if len(set(p)) == 1:
        return 'constant'
    if any(all(p[j] == y[j & bit] for j in range(8)) for bit in (1,2,4)):
        return 'one_field'
    return 'other'


def diagnose(rows):
    result = {}
    for name in ('incomplete','exact','constant','one_field','other'):
        selected = [r for r in rows if pattern(r) == name]
        scores = fresh_scores(selected)
        result[name] = dict(cases=[[r['model'],r['case']] for r in selected],
                            isolated=scores['isolated'],overlap=scores['overlap'])
    return result


def report():
    return dict(first=diagnose(initial()['fresh']), additional=diagnose(direct()['responses']))


if __name__ == '__main__':
    print(json.dumps(report(), indent=2))
