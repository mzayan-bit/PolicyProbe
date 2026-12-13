"""Exchange one model's matched Boolean policy decisions via answer-free CSV."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path

from .structures import MODELS, cases, plan
from .structures_analysis import analyze

HEADER = ['id', 'prompt', 'answer']
DECISIONS = {'allow': True, 'deny': False, 'unknown': None}


def prompts():
    """Use the first frozen schedule as a canonical order for new evaluations."""
    truth = {(r['case'], r['state']): r for r in cases()}
    rows = {}
    for task in plan():
        if task['model'] != MODELS[0]:
            break
        prompt = task['prompt']
        key = 'p' + sha256(prompt.encode('utf-8')).hexdigest()
        if key in rows:
            raise ValueError('duplicate prompt')
        rows[key] = dict(truth[task['case'], task['state']], prompt=prompt,
                         reverse=task['reverse'])
    if len(rows) != 192:
        raise ValueError('incomplete prompt schedule')
    return rows


def export(path):
    rows = prompts()
    with path.open('x', newline='', encoding='utf-8') as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(HEADER)
        for key, row in rows.items():
            writer.writerow([key, row['prompt'], ''])


def score(path, model='external'):
    if not model.strip():
        raise ValueError('model name is empty')
    remaining = prompts()
    scored = []
    with path.open(newline='', encoding='utf-8-sig') as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != HEADER:
            raise ValueError('expected header id,prompt,answer')
        for fields in reader:
            if len(fields) != 3:
                raise ValueError(f'expected three fields on line {reader.line_num}')
            key, prompt, answer = fields
            if key not in remaining:
                raise ValueError(f'duplicate or unknown id on line {reader.line_num}')
            row = remaining.pop(key)
            if prompt != row['prompt']:
                raise ValueError(f'changed prompt on line {reader.line_num}')
            decision = answer.strip().lower()
            if decision not in DECISIONS:
                raise ValueError(f'expected allow, deny or unknown on line {reader.line_num}')
            scored.append(dict(row, model=model, answer=DECISIONS[decision]))
    if remaining:
        raise ValueError(f'missing {len(remaining)} rows')
    return analyze(scored)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='mode', required=True)
    commands.add_parser('export').add_argument('path', type=Path)
    scorer = commands.add_parser('score')
    scorer.add_argument('path', type=Path)
    scorer.add_argument('--model', default='external')
    args = parser.parse_args()
    if args.mode == 'export':
        export(args.path)
    else:
        print(json.dumps(score(args.path, args.model), indent=2))


if __name__ == '__main__':
    main()
