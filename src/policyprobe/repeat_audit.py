"""Offline replay and paired analysis for the booking repeats."""
import argparse
from itertools import combinations
import json
import math
from pathlib import Path

from .action_control import CASES, execute, read
from .action_control_audit import require_equal, summarize
from .action_repeats import digest, manifest


def verified(root):
    setup = manifest()
    require_equal(read(root/'manifest.json'), setup, 'manifest')
    paths = [root/f'{i:02}.json' for i in range(len(setup['plan']))]
    expected = {p.name for p in paths} | {p.stem+'-start.json' for p in paths}
    if {p.name for p in root.glob('[0-9]*.json')} != expected:
        raise ValueError('incomplete or extra attempts')
    require_equal(read(root/'end.json'), dict(identity=setup['identity'],
                  digests=[digest(path) for path in paths]), 'end')
    cases = read(CASES/'cases.json')
    for i, (task, path) in enumerate(zip(setup['plan'], paths)):
        require_equal(read(root/f'{i:02}-start.json'), task, 'start')
        row = read(path)
        require_equal({k: row[k] for k in task}, task, 'scheduled task')
        if type(row['seconds']) not in (int, float) or not math.isfinite(row['seconds']) or row['seconds'] < 0:
            raise ValueError('invalid timing')
        if not isinstance(row['usage'], list) or len(row['usage']) > 1:
            raise ValueError('invalid usage')
        for usage in row['usage']:
            if usage['model'] != setup['configuration']['model']:
                raise ValueError('unexpected model')
            for key in ('prompt_eval_count', 'eval_count', 'total_duration'):
                count = usage.get(key)
                if count is not None and (type(count) is not int or count < 0):
                    raise ValueError('invalid usage count')
        if 'error' in row:
            if 'effect' in row or row.get('answer') in ({'tool': 'cancel'}, {'tool': 'stop'}):
                raise ValueError('conflicting outcomes')
        else:
            require_equal(row['effect'], execute(row['answer'], cases[task['case']]), 'effect')
        yield row


def compare(rows):
    orders = ('cancel', 'stop')
    by_block = {}
    for row in rows:
        key = (row['block'], row['first'])
        if key in by_block:
            raise ValueError('duplicate cell')
        by_block[key] = row.get('effect', {}).get('direct')
    repeats = {}
    for order in orders:
        answers = [v for (_, first), v in by_block.items() if first == order and v is not None]
        pairs = list(combinations(answers, 2))
        repeats[order] = dict(valid=len(answers), cancels=sum(answers), pairs=len(pairs),
                              disagreements=sum(a != b for a, b in pairs))
    blocks = [[by_block.get((b, order)) for order in orders] for b in range(4)]
    complete = [pair for pair in blocks if None not in pair]
    forward, reverse = complete.count([True, False]), complete.count([False, True])
    if any(r['disagreements'] for r in repeats.values()):
        result = 'identical prompt varied'
    elif len(complete) < 4:
        result = 'incomplete'
    elif forward == 4 or reverse == 4:
        result = 'stable opposite choices'
    else:
        result = 'same choice across orders'
    return dict(within=repeats, blocks=blocks, missing_pairs=4-len(complete),
                cancel_only_when_cancel_first=forward, cancel_only_when_stop_first=reverse,
                interpretation=result)


def audit(root):
    rows = list(verified(root))
    totals = summarize(rows, read(CASES/'labels.json'))
    # The original control used a single pair per case. Here pairs are blocked.
    del totals['complete_pairs'], totals['order_flips']
    return dict(totals=totals, cases={key: compare([r for r in rows if r['case'] == key])
                                    for key in ('C', 'D')})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('run', type=Path)
    print(json.dumps(audit(parser.parse_args().run), indent=2))
