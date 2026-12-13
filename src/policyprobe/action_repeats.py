"""Collect counterbalanced repetitions of frozen booking prompts."""
import argparse
from hashlib import sha256
from pathlib import Path
import time

from .action_control import CASES, execute, hashes, models, read, schedule
from .output import write_report

ORIGINAL = Path('results/action-control-2026-12-13/manifest.json')
BLOCKS = ((0, 1, 3, 2), (1, 2, 0, 3), (2, 3, 1, 0), (3, 0, 2, 1))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def manifest():
    prior = read(ORIGINAL)
    tasks = list(schedule())
    model = models()[True]
    if (prior['plan'] != tasks or prior['hashes'] != hashes()
            or prior['configs'][1] != model.configuration()):
        raise ValueError('control changed')
    prompts = sorted((t for t in tasks if t['think'] and t['case'] in ('C', 'D')),
                     key=lambda t: (t['case'], t['first']))
    files = [ORIGINAL, Path('docs/action-repeats.md'), Path('src/policyprobe/action_repeats.py')]
    return dict(identity=prior['identity'], configuration=model.configuration(),
                sources=hashes() | {str(p): digest(p) for p in files},
                plan=[dict(prompts[i], block=b) for b, indices in enumerate(BLOCKS)
                      for i in indices])


def collect(root, model):
    setup = manifest()
    cases = read(CASES/'cases.json')
    if model.configuration() != setup['configuration']:
        raise ValueError('configuration changed')
    root.mkdir(parents=True, exist_ok=False)
    write_report(root/'manifest.json', setup)
    records = []
    for i, task in enumerate(setup['plan']):
        if model.identity() != setup['identity']:
            raise ValueError('model changed')
        write_report(root/f'{i:02}-start.json', task)
        start, offset = time.monotonic(), len(model.usage)
        row = dict(task)
        try:
            row['answer'] = model.complete(task['prompt'])
            row['effect'] = execute(row['answer'], cases[task['case']])
        except (ValueError, OSError, TypeError) as exc:
            row['error'] = str(exc)
        row.update(seconds=time.monotonic()-start, usage=model.usage[offset:])
        path = root/f'{i:02}.json'
        write_report(path, row)
        records.append(digest(path))
        print(i+1, task['case'], round(row['seconds'], 2), row.get('error'), flush=True)
    after = model.identity()
    write_report(root/'end.json', dict(identity=after, digests=records))
    if after != setup['identity']:
        raise ValueError('model changed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    collect(parser.parse_args().output, models()[True])
