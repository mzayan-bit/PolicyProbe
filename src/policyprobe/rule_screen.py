"""Descriptive screening trade-offs using already labelled development examples."""
from itertools import combinations
import json

from .structured import ROOT, read
from .structured_audit import audit
from .transfer_grid import STRUCTURED, report


def screens():
    comparisons = audit(STRUCTURED)['comparisons']
    grids = report()
    labels = read(ROOT/'labels.json')
    results = {}
    for mode in ('plain', 'restricted'):
        results[mode] = {}
        for name, indices in [('initial', [0]), ('plus_denial', [0, 3]),
                              ('plus_preserving', [0, 2, 3]), ('all_six', list(range(6))),
                              *((f'pair_{a}_{b}', [0, a, b]) for a, b in combinations(range(1, 6), 2))]:
            accepted = []
            for pair, cell in zip(comparisons, (g for g in grids if g['mode'] == mode), strict=True):
                if pair[mode]['valid'] and all(pair[mode]['decisions'][i] is labels[pair['case']][i][0]
                                               for i in indices):
                    accepted.append(cell)
            results[mode][name] = dict(
                labels_per_policy=len(indices), accepted=len(accepted),
                erroneous=sum(bool(g['grid']['wrong_allow'] or g['grid']['wrong_stop'])
                              for g in accepted),
                rules_with_wrong_allow=sum(g['grid']['wrong_allow'] > 0 for g in accepted),
                rules_with_wrong_stop=sum(g['grid']['wrong_stop'] > 0 for g in accepted),
                accepted_ids=[[g['model'], g['case'], g['kind']] for g in accepted])
    return results


if __name__ == '__main__':
    print(json.dumps(screens(), indent=2))
