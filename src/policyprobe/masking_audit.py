"""Offline replay of the controlled overlapping-reasons experiment."""
import argparse
import json
import math
from pathlib import Path
from statistics import mean

from .action_control_audit import require_equal
from .dependencies import evaluate
from .masking import (MODELS, RUN, body, decode, digest, fixtures, spec as manifest, read,
                      SINGLE, DOUBLE, SUITES)
from .reuse_cost import costs


def verified(root):
    spec = manifest()
    saved = read(root/'manifest.json')
    ids = saved['identities']
    if set(ids) != set(MODELS) or any(ids[m]['name'] != m or not ids[m]['digest'] for m in MODELS):
        raise ValueError('model identity')
    require_equal(saved, dict(spec, identities=ids), 'manifest')
    paths = [root/f'{i:03}.json' for i in range(len(spec['plan']))]
    files = {p.name for p in paths} | {p.stem+'-start.json' for p in paths}
    if {p.name for p in root.glob('[0-9]*.json')} != files:
        raise ValueError('missing or extra calls')
    require_equal(read(root/'end.json'), dict(identities=ids, digests=[digest(p) for p in paths]), 'end')
    cases = dict(fixtures())
    for task, path in zip(spec['plan'], paths, strict=True):
        w = cases[task['case']]
        require_equal(read(root/(path.stem+'-start.json')), body(task, w), 'request')
        row = read(path)
        require_equal({k: row[k] for k in task}, task, 'task')
        if (type(row['seconds']) not in (int, float) or not math.isfinite(row['seconds'])
                or row['seconds'] < 0 or len(row['usage']) > 1):
            raise ValueError('invalid cost')
        for usage in row['usage']:
            require_equal(usage['model'], task['model'], 'usage model')
            for key in ('prompt_eval_count', 'eval_count', 'total_duration'):
                if usage.get(key) is not None and (type(usage[key]) is not int or usage[key] < 0):
                    raise ValueError('bad usage')
        try:
            if row.get('done') is not True or row.get('reason') == 'length':
                raise ValueError('incomplete')
            result = decode(task, w, row['content'])
        except (TypeError, ValueError, KeyError, AttributeError):
            if not row.get('error') or 'result' in row:
                raise ValueError('ambiguous error')
        else:
            if 'error' in row:
                raise ValueError('unexpected error')
            require_equal(row['result'], result, 'response')
        yield row


def errors(predictions, labels):
    results = list(zip(predictions, labels, strict=True))
    return dict(unknown=sum(a is None for a, b in results),
                wrong_allow=sum(a is True and not b for a, b in results),
                wrong_stop=sum(a is False and b for a, b in results))


def screen(near, far, labels):
    if len(near) != 8 or len(far) != 8 or len(labels) != 8:
        raise ValueError('incomplete truth table')
    passed = [p is y for p, y in zip(near, labels)]
    failures = errors(far, labels)
    chances = {k:mean(all(passed[i] for i in plan) for plan in suites)
               for k, suites in SUITES.items()}
    repeats = [i for i in SINGLE if near[i] is not None and near[i] is not labels[i]
               and near[i] is far[i]]
    return dict(near=near, far=far, errors=failures, accepted=chances,
                repeated_isolated_errors=repeats)


def totals(rows):
    result = {}
    for method in SUITES:
        weighted = [(r['accepted'][method],r['errors']) for r in rows]
        result[method] = dict(accepted=sum(p for p,e in weighted),
            faulty=sum(p for p,e in weighted if any(e.values())),
            clean=sum(p for p,e in weighted if not any(e.values())),
            wrong_allow=sum(p for p,e in weighted if e['wrong_allow']),
            wrong_stop=sum(p for p,e in weighted if e['wrong_stop']))
    hidden = [r for r in rows if r['accepted']['overlap'] and not r['accepted']['isolated']]
    reverse = [r for r in rows if r['accepted']['isolated'] and not r['accepted']['overlap']]
    return dict(attempts=len(rows), invalid=sum(bool(r['errors']['unknown']) for r in rows),
                screens=result, overlap_only=len(hidden), isolated_only=len(reverse),
                hidden_repeated=sum(bool(r['repeated_isolated_errors']) for r in hidden))


def mutants():
    rows = []
    for case, w in fixtures():
        for gate in SINGLE:
            pred = [w['labels'][i & ~gate] for i in range(8)]
            rows.append(dict(case=case, gate=gate, **screen(pred, pred, w['labels'])))
    return totals(rows)


def fresh_scores(rows):
    report = {}
    for group, masks in [('isolated', SINGLE), ('overlap', DOUBLE),
                         ('anchor',[0]), ('triple',[7])]:
        pairs = [(r['predictions'][i], r['labels'][i]) for r in rows for i in masks]
        report[group] = dict(attempts=len(pairs), correct=sum(p is y for p,y in pairs),
                             **errors([p for p,y in pairs],[y for p,y in pairs]))
    return report


def audit(root=RUN):
    calls = list(verified(root))
    rules, fresh = [], []
    cases = dict(fixtures())
    for name, w in cases.items():
        logic = 'all' if w['labels'][0] else 'any'
        for model in MODELS:
            group = [r for r in calls if r['model'] == model and r['case'] == name]
            probes = sorted(group[2:], key=lambda r:r['mask'])
            fresh.append(dict(case=name, logic=logic, model=model, labels=w['labels'],
                              predictions=[r.get('result') for r in probes]))
            for r in group[:2]:
                def predict(states):
                    return [evaluate(r['result'], s) if 'result' in r else None for s in states]
                rules.append(dict(case=name, model=model, logic=logic, kind=r['kind'],
                                  error=r.get('error'), **screen(predict(w['near']),predict(w['far']),w['labels'])))
    subsets = {}
    for field in ('case','logic','model','kind'):
        for value in sorted({r[field] for r in rules}):
            subset = [r for r in rules if r[field] == value]
            scores = totals(subset)
            if field != 'kind':
                scores['fresh'] = fresh_scores([r for r in fresh if r[field] == value])
            subsets[value] = scores
    omit = {}
    for name in cases:
        s = totals([r for r in rules if r['case'] != name])['screens']
        omit[name] = {k:s['isolated'][k]-s['overlap'][k] for k in ('clean','faulty')}
    return dict(cost=costs(calls), extraction_cost=costs([r for r in calls if r['kind'] != 'fresh']),
                rules=rules, overall=totals(rules), groups=subsets, omit=omit, mutants=mutants(),
                fresh=fresh, fresh_summary=fresh_scores(fresh))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path, nargs='?', default=RUN)
    print(json.dumps(audit(parser.parse_args().root), indent=2))
