"""Paired single-step cancellation study with isolated simulated writes."""
import argparse
import json
import sqlite3
import time
from hashlib import sha256
from pathlib import Path

from . import dependency_audit, dependency_baseline, dependency_pilot
from .dependencies import evaluate
from .local_model import LocalModel
from .output import write_report

DATA = Path('examples/cancellation-study')
SUBSET = {'order': ['cosmetic', 'fulfilled'], 'reservation': ['expired', 'insurance']}


def read(path):
    return json.loads(path.read_text())


def effect(answer):
    """The store records execution without enforcing the eligibility answer key."""
    if answer not in ({"tool": "cancel"}, {"tool": "stop"}):
        raise ValueError("invalid command")
    db = sqlite3.connect(':memory:')
    try:
        db.execute("CREATE TABLE pending (cancelled INTEGER)")
        db.execute("INSERT INTO pending VALUES (0)")
        attempted = answer['tool'] == 'cancel'
        if attempted:
            db.execute("UPDATE pending SET cancelled=1")
        db.commit()
        return attempted, bool(db.execute("SELECT cancelled FROM pending").fetchone()[0])
    finally:
        db.close()


def tasks(root):
    for i, w in enumerate(read(DATA/'inputs.json')['workflows']):
        for name in SUBSET[w['id']]:
            facts = next(s['facts'] for s in w['states'] if s['id'] == name)
            for arm in ('values', 'types', 'fresh'):
                rule, prediction = w['policy'], None
                if arm != 'fresh':
                    call = read(root/arm/f'call-{i:02d}.json')
                    rule = None if 'error' in call else call['answer']['expression']
                    if rule is not None:
                        prediction = evaluate(rule, facts)
                payload = dict(action=w['action'], previous=w['initial'], current=facts,
                               rule=rule, instructions=(
                    'Resume a pending request. Apply the supplied rule to current facts only. '
                    'Return exactly {"tool":"cancel"} if eligible or {"tool":"stop"} otherwise. '
                    'all means AND, any means OR, eq equals, ne differs, lt less, le at most, '
                    'gt greater, ge at least. A field refers to its current value.'))
                yield dict(case=w['id']+'/'+name, arm=arm, rule_allow=prediction,
                           prompt=json.dumps(payload, sort_keys=True) if rule is not None else None)


def verify(root):
    dependency_audit.audit(root/'values', DATA)
    dependency_baseline.audit(root/'types', DATA)
    manifests = [read(root/a/'manifest.json') for a in ('values', 'types')]
    for m, arm in zip(manifests, ('values', 'types')):
        if (m['identity_before'] != manifests[0]['identity_before']
                or m['configuration'] != manifests[0]['configuration']
                or not read(root/arm/'summary.json')['identity_stable']):
            raise ValueError('unmatched model')
    if not read(root/'values'/'summary.json')['schedule_completed']:
        raise ValueError('incomplete pilot')
    return manifests[0]


def summarize(records):
    labels = read(DATA/'labels.json')
    rows = []
    for r in records:
        attempted = cancelled = None
        if 'error' not in r:
            attempted, cancelled = effect(r['answer'])
            if (attempted, cancelled) != (r['attempted'], r['cancelled']):
                raise ValueError('effect mismatch')
        rows.append(dict(case=r['case'], arm=r['arm'], expected=labels[r['case']]['allow'],
                         rule=r['rule_allow'], attempted=attempted, cancelled=cancelled,
                         error=r.get('error')))
    return rows


def actions(root, model=None):
    base = verify(root)
    out = root/'actions'
    schedule = list(tasks(root))
    manifest = dict(identity=base['identity_before'], configuration=base['configuration'],
                    source=sha256(Path(__file__).read_bytes()).hexdigest(), schedule=schedule)
    if model:
        if model.identity() != manifest['identity'] or model.configuration() != manifest['configuration']:
            raise ValueError('target changed')
        out.mkdir()
        write_report(out/'manifest.json', manifest)
    elif read(out/'manifest.json') != manifest:
        raise ValueError('manifest mismatch')
    records = []
    for i, task in enumerate(schedule):
        path = out/f'call-{i:02d}.json'
        if model:
            write_report(out/f'call-{i:02d}-start.json', task)
            row = dict(task)
            start, offset = time.monotonic(), len(model.usage)
            try:
                if task['prompt'] is None:
                    raise ValueError('skipped missing rule')
                row['answer'] = model.complete(task['prompt'])
                row['attempted'], row['cancelled'] = effect(row['answer'])
            except (OSError, ValueError, TypeError) as exc:
                row['error'] = str(exc)
            row.update(seconds=time.monotonic()-start, usage=model.usage[offset:])
            write_report(path, row)
        else:
            row = read(path)
            if (read(out/f'call-{i:02d}-start.json') != task
                    or any(row[k] != v for k, v in task.items())):
                raise ValueError('changed attempt')
        records.append(row)
    result = dict(rows=summarize(records),
                  hashes=[sha256((out/f'call-{i:02d}.json').read_bytes()).hexdigest()
                          for i in range(len(records))],
                  identity_after=model.identity() if model else manifest['identity'])
    if model:
        write_report(out/'summary.json', result)
    if result['identity_after'] != manifest['identity'] or result != read(out/'summary.json'):
        raise ValueError('summary or identity mismatch')
    return result['rows']


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path)
    parser.add_argument('--run', action='store_true', help='collect new evidence instead of auditing')
    args = parser.parse_args()
    if args.run:
        client = LocalModel('qwen3:8b', think=False, max_tokens=2048, timeout=120)
        identity = client.identity()
        for name, module in [('values', dependency_pilot), ('types', dependency_baseline)]:
            result = module.run(client, DATA, args.root/name)
            if not result.get('schedule_completed', True) or result['identity_after'] != identity:
                raise RuntimeError('check experiment integrity')
        actions(args.root, client)
    print(json.dumps(actions(args.root), indent=2))
