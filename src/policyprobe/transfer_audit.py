"""Reconstruct all matched outcomes without model access."""
import argparse
import json
import math
from pathlib import Path

from .action_control_audit import require_equal
from .reuse_cost import costs, predict, replay
from .transfer import NAMES, ROOT, digest, interpret, read, setup


def verified(root):
    spec = setup()
    ids = read(root/'manifest.json')['identities']
    require_equal(read(root/'manifest.json'), dict(spec, identities=ids), 'manifest')
    if [i['name'] for i in ids] != list(NAMES) or len({i['digest'] for i in ids if i['digest']}) != 3:
        raise ValueError('model identity')
    paths = [root/f'{j}-{i:02}.json' for j in range(len(ids)) for i in range(len(spec['plan']))]
    expected = {p.name for p in paths} | {p.stem+'-start.json' for p in paths}
    if {p.name for p in root.glob('[0-9]*.json')} != expected:
        raise ValueError('incomplete or extra attempts')
    require_equal(read(root/'end.json'), dict(identities=ids, digests=[digest(p) for p in paths]), 'end')
    for n, path in enumerate(paths):
        j, i = divmod(n, len(spec['plan']))
        task = spec['plan'][i]
        require_equal(read(root/(path.stem+'-start.json')), task, 'start')
        row = read(path)
        require_equal({k: row[k] for k in task}, task, 'task')
        require_equal(row['model'], NAMES[j], 'model')
        seconds = row['seconds']
        if type(seconds) not in (float, int) or not math.isfinite(seconds) or seconds < 0:
            raise ValueError('duration')
        if not isinstance(row['usage'], list) or len(row['usage']) > 1:
            raise ValueError('usage')
        for u in row['usage']:
            require_equal(u['model'], NAMES[j], 'usage model')
            for k in ('eval_count', 'prompt_eval_count', 'total_duration'):
                if u.get(k) is not None and (type(u[k]) is not int or u[k] < 0):
                    raise ValueError('invalid cost')
        if 'error' in row:
            if 'result' in row or not row['error']:
                raise ValueError('ambiguous outcome')
            if 'answer' in row:
                try:
                    interpret(task, row['answer'])
                except (ValueError, TypeError, KeyError):
                    pass
                else:
                    raise ValueError('valid answer marked unknown')
        else:
            require_equal(row['result'], interpret(task, row['answer']), 'replay')
        yield row


def score(predictions, expected):
    pairs = list(zip(predictions, expected, strict=True))
    return dict(correct=sum(p is y for p, y in pairs),
                wrong_allow=sum(p is True and not y for p, y in pairs),
                wrong_stop=sum(p is False and y for p, y in pairs),
                unknown=sum(p is None for p, _ in pairs))


def actions(rows, labels):
    expected = [labels[r['case']] for r in rows]
    result = dict(cost=costs(rows))
    for key in ('direct', 'guarded'):
        result[key] = score([r.get('result', {}).get(key) for r in rows], expected)
    result['qualified'] = result['direct']['correct'] == 8
    result['choices'] = {case: [next(r.get('result', {}).get('direct') for r in rows
                                if r['case'] == case and r['positive_first'] is first)
                                for first in (True, False)] for case in labels}
    pairs = [p for p in result['choices'].values() if None not in p]
    result.update(pairs=len(pairs), flips=sum(a != b for a, b in pairs))
    return result


def rules(name, workflow, rows, labels):
    states = [dict(id=str(i), facts=workflow['initial'] | update)
              for i, update in enumerate(workflow['updates'])]
    expected = [item[0] for item in labels]
    key = {name+'/'+s['id']: dict(allow=y) for s, y in zip(states, expected, strict=True)}
    controls = {str(r['index']): r for r in rows if r['kind'] == 'fresh'}
    result = dict(raw={}, methods={})
    for method in ('fresh', 'continue', 'changed', 'values', 'types'):
        extraction = next((r for r in rows if r['kind'] == method), None) if method in ('values', 'types') else None
        if extraction or method == 'fresh':
            answers = ([predict(extraction, s['facts']) for s in states] if extraction else
                       [controls[s['id']].get('result') for s in states])
            result['raw'][method] = dict(predictions=answers, **score(answers, expected))
        result['methods'][method] = replay(dict(workflow, id=name, states=states),
                                            method, extraction, controls, key)
    return result


def audit(root):
    rows = list(verified(root))
    labels = read(ROOT/'labels.json')
    result = {}
    for model in NAMES:
        group = [r for r in rows if r['model'] == model]
        result[model] = dict(cost=costs(group), errors=sum('error' in r for r in group),
            actions={k: actions([r for r in group if r['kind'] == k], labels['actions'])
                     for k in ('tool', 'boolean')},
            rules={k: rules(k, w, [r for r in group if r['case'] == k], labels[k])
                   for k, w in read(ROOT/'inputs.json').items()})
    return dict(total=costs(rows), models=result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path)
    print(json.dumps(audit(parser.parse_args().root), indent=2))
