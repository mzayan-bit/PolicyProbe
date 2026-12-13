"""Post hoc checks. Keep all failures in the denominator."""
import json
from collections import Counter

from .structures import ROOT, MODELS
from .structures_audit import replay
from .structures_analysis import contrast


def sensitivity(root=ROOT):
    rows, records = replay(root)
    result = {}
    for favor_multiple in (False, True):
        completed = []
        for r in rows:
            if r['answer'] is None:
                correct = (len(r['reasons']) > 1) == favor_multiple
                r = dict(r, answer=r['label'] if correct else not r['label'])
            completed.append(r)
        result['upper' if favor_multiple else 'lower'] = contrast(completed)
    result['error_counts'] = dict(Counter(r['error'] for r in records if 'error' in r))
    result['unknowns'] = {m: [sum(r['answer'] is None and r['model']==m and
                            (len(r['reasons'])>1)==many for r in rows)
                            for many in (False,True)] for m in MODELS}
    result['complete_models'] = contrast([r for r in rows if not any(result['unknowns'][r['model']])])
    result['by_label'] = {str(y):contrast([r for r in rows if r['label'] is y]) for y in (False,True)}
    return result


if __name__ == '__main__':
    print(json.dumps(sensitivity(),indent=2))
