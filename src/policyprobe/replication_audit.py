"""Offline replay of the six-family permission-rule experiment."""
import argparse
import json
import math
from pathlib import Path
from statistics import mean

from .action_control_audit import require_equal
from .dependencies import evaluate
from .replication import MODELS, ORACLE, RUN, body, decode, digest, fixtures, manifest, read
from .reuse_cost import costs


def verified(root):
    spec = manifest()
    saved = read(root/'manifest.json')
    ids = saved['identities']
    if set(ids) != set(MODELS) or any(ids[m]['name'] != m or not ids[m]['digest'] for m in MODELS):
        raise ValueError('model identity')
    require_equal(saved, dict(spec, identities=ids), 'manifest')
    paths = [root/f'{i:02}.json' for i in range(len(spec['plan']))]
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


def evaluate_rule(row, w, fresh):
    name = row['case']
    def expected(f):
        return ORACLE[name](*f.values())
    def decide(f):
        return evaluate(row['result'], f) if 'result' in row else None
    def errors(facts, predictions):
        pairs = [(expected(f), p) for f, p in zip(facts, predictions, strict=True)]
        return dict(wrong_allow=sum(p is True and not y for y, p in pairs),
                    wrong_stop=sum(p is False and y for y, p in pairs),
                    unknown=sum(p is None for _, p in pairs))
    valid = 'result' in row
    passed = [decide(f) is expected(f) for f in w['examples']]
    grid = errors(w['grid'], map(decide, w['grid']))
    witnesses = {}
    if valid:
        for state in w['grid']:
            if expected(state) != decide(state):
                direction = 'wrong_stop' if expected(state) else 'wrong_allow'
                witnesses.setdefault(direction, state)
    fallback = errors(w['probes'], [r.get('result') for r in fresh])
    reused = errors(w['probes'], map(decide, w['probes']))
    screens = {}
    for screen, plans in w['screens'].items():
        p = mean(all(passed[i] for i in plan) for plan in plans) if plans else 0
        screens[screen] = dict(accepted=p, clean=p*int(not any(grid.values())),
            bad_allow=p*int(grid['wrong_allow'] > 0), bad_stop=p*int(grid['wrong_stop'] > 0),
            seconds=row['seconds']+(1-p)*sum(r['seconds'] for r in fresh),
            fallback_calls=2*(1-p),
            **{'probe_'+k:p*reused[k]+(1-p)*fallback[k] for k in fallback})
    return dict(model=row['model'], case=name, kind=row['kind'], format=row['format'],
                valid=valid, passed=passed, grid=grid, screens=screens,
                witnesses=witnesses, error=row.get('error'))


def summarize(rows):
    out = {}
    for name in rows[0]['screens']:
        values = [r['screens'][name] for r in rows]
        totals = {k:sum(v[k] for v in values) for k in values[0]}
        a = totals['accepted']
        totals['erroneous'] = a-totals['clean']
        totals['conditional_error'] = (a-totals['clean'])/a if a else None
        out[name] = totals
    return dict(attempts=len(rows), valid=sum(r['valid'] for r in rows), screens=out)


def differences(rows):
    return {k:round(mean(r['screens']['targeted'][k]-r['screens']['uniform'][k]
                         for r in rows), 6) for k in ('clean','bad_allow','bad_stop','seconds')}


def audit(root=RUN):
    calls = list(verified(root))
    cases = dict(fixtures())
    rules, probes = [], []
    for model in MODELS:
        for case, w in cases.items():
            group = [r for r in calls if (r['model'],r['case']) == (model,case)]
            fresh = group[4:]
            for r, facts in zip(fresh, w['probes'], strict=True):
                probes.append(dict(model=model, case=case, expected=ORACLE[case](*facts.values()),
                                   result=r.get('result')))
            rules.extend(evaluate_rule(r, w, fresh) for r in group[:4])
    return dict(cost=costs(calls), fresh_cost=costs([r for r in calls if r['kind']=='fresh']),
                probes=probes, overall=summarize(rules), difference=differences(rules),
                families={n:summarize([r for r in rules if r['case']==n]) for n in cases},
                omit={n:differences([r for r in rules if r['case']!=n]) for n in cases},
                by_input={k:summarize([r for r in rules if r['kind']==k]) for k in ('values','types')},
                by_arm={m+' '+fmt:summarize([r for r in rules if r['model']==m and r['format']==fmt])
                        for m in MODELS for fmt in ('plain','restricted')}, rules=rules)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path, nargs='?', default=RUN)
    print(json.dumps(audit(parser.parse_args().root), indent=2))
