"""Post hoc finite truth-table checks outside the six development snapshots."""
from itertools import product
import json
from pathlib import Path

from .dependencies import evaluate
from .structured import RUN, ROOT, NAMES, read
from .structured_audit import audit

STRUCTURED = Path('results/structured-2026-12-13')


def grid(name):
    bits = (False, True)
    if name == 'library':
        for count, express, hold, display in product(range(11), bits, bits, ('Mia', 'Mina')):
            yield dict(count=count, express=express, hold=hold, display=display), (
                count < 10 and not express and not hold)
    elif name == 'museum':
        for age, member, display in product(range(101), bits, ('Noor', 'Nora')):
            yield dict(age=age, active_member=member, display=display), age <= 12 or member
    else:
        raise ValueError('unknown domain')


def check_grid(name, workflow, rule):
    exposed = [workflow['initial'] | u for u in workflow['updates']]
    rows = [(s, y) for s, y in grid(name) if s not in exposed]
    if len(exposed) != 6 or len(rows) != {'library': 82, 'museum': 398}[name]:
        raise ValueError('development split changed')
    result = dict(states=len(rows), eligible=sum(y for s, y in rows),
                  wrong_allow=0, wrong_stop=0, witnesses={})
    for state, label in rows:
        if evaluate(rule, state) != label:
            key = 'wrong_stop' if label else 'wrong_allow'
            result[key] += 1
            result['witnesses'].setdefault(key, state)
    return result


def report():
    study = audit(STRUCTURED)
    workflows = read(ROOT/'inputs.json')
    output = []
    for cell in study['comparisons']:
        name = cell['case']
        j = NAMES.index(cell['model'])
        i = 2 * (name == 'museum') + (cell['kind'] == 'types')
        for mode, path in [('plain', RUN/f'{j}-{16 + 8*(i//2) + i%2}.json'),
                           ('restricted', STRUCTURED/f'{j}-{i}.json')]:
            record = read(path)
            if (record['case'], record['kind'], record['model']) != (name, cell['kind'], cell['model']):
                raise ValueError('unmatched extraction')
            row = dict(model=cell['model'], case=name, kind=cell['kind'], mode=mode,
                       initial=cell[mode]['initial'], development_correct=cell[mode]['correct'])
            row['grid'] = (check_grid(name, workflows[name], record['answer']['expression'])
                           if cell[mode]['valid'] else None)
            output.append(row)
    return output


if __name__ == '__main__':
    print(json.dumps(report(), indent=2))
