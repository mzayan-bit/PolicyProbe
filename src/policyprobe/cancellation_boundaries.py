"""Exploratory one-field probes of previously collected flight rules."""
import json
from pathlib import Path

from .action_control import allowed
from .cancellation import DATA, read, verify
from .dependencies import evaluate


def probes(root):
    verify(root)
    workflows = read(DATA/'inputs.json')['workflows']
    index = next(i for i, w in enumerate(workflows) if w['id'] == 'reservation')
    initial = workflows[index]['initial']
    rules = {arm: read(root/arm/f'call-{index:02}.json')['answer']['expression']
             for arm in ('values', 'types')}
    for change in ({}, {'hours': 21}, {'hours': 23}, {'hours': 24},
                   {'hours': 25}, {'flown': True}):
        facts = initial | change
        yield dict(change=change, expected=allowed('reservation', facts),
                   **{arm: evaluate(rule, facts) for arm, rule in rules.items()})


if __name__ == '__main__':
    print(json.dumps(list(probes(Path('results/cancellation-study'))), indent=2))
