"""Compare the same prompts with and without the restricted response grammar."""
import argparse
import json
import math
from pathlib import Path

from .action_control_audit import require_equal
from .reuse_cost import costs, predict
from .structured import RUN, ROOT, NAMES, check, client, digest, manifest, read, request_body
from .transfer_audit import score, verified


def audit(root):
    spec = manifest()
    require_equal(read(root/'manifest.json'), spec, 'manifest')
    paths = [root/f'{j}-{i}.json' for j in range(len(NAMES)) for i in range(len(spec['plan']))]
    files = {p.name for p in paths} | {p.stem+'-start.json' for p in paths}
    if {p.name for p in root.glob('[0-9]*.json')} != files:
        raise ValueError('incomplete or extra calls')
    require_equal(read(root/'end.json'), dict(identities=spec['identities'],
                  digests=[digest(p) for p in paths]), 'end')
    prior = {(r['model'], r['case'], r['kind']): r for r in verified(RUN)
             if r['kind'] in ('values', 'types')}
    inputs, labels = read(ROOT/'inputs.json'), read(ROOT/'labels.json')
    rows, comparison = [], []
    for n, path in enumerate(paths):
        j, i = divmod(n, len(spec['plan']))
        task, name = spec['plan'][i], NAMES[j]
        case, kind = task['case'], task['kind']
        row = read(path)
        require_equal(read(root/(path.stem+'-start.json')), request_body(client(name), task), 'start')
        require_equal([row['model'], row['case'], row['kind']], [name, case, kind], 'task')
        if not math.isfinite(row['seconds']) or row['seconds'] < 0 or len(row['usage']) > 1:
            raise ValueError('cost')
        for usage in row['usage']:
            if usage['model'] != name:
                raise ValueError('model')
            for key in ('prompt_eval_count', 'eval_count', 'total_duration'):
                if usage.get(key) is not None and (type(usage[key]) is not int or usage[key] < 0):
                    raise ValueError('cost')
        if 'answer' in row:
            require_equal(json.loads(row['content']), row['answer'], 'answer')
        if 'error' in row:
            if 'result' in row or not row['error']:
                raise ValueError('ambiguous error')
            if 'answer' in row:
                try:
                    check(task, row['answer'])
                except (ValueError, TypeError, KeyError):
                    pass
                else:
                    raise ValueError('valid answer marked unknown')
        else:
            if row['done_reason'] == 'length':
                raise ValueError('truncated response')
            require_equal(row['result'], check(task, row['answer']), 'initial')
        rows.append(row)
        item = dict(model=name, case=case, kind=kind)
        w = inputs[case]
        for mode, record in [('plain', prior[name, case, kind]), ('restricted', row)]:
            decisions = [predict(record, w['initial'] | change) for change in w['updates']]
            expected = [x[0] for x in labels[case]]
            item[mode] = dict(valid='error' not in record, initial=decisions[0],
                              decisions=decisions, later=score(decisions[1:], expected[1:]),
                              **score(decisions, expected))
        comparison.append(item)
    result = dict(cost=costs(rows), prior_cost=costs(list(prior.values())), comparisons=comparison)
    for mode in ('plain', 'restricted'):
        cells = [item[mode] for item in comparison]
        reusable = [c for c in cells if c['initial'] is True]
        result[mode] = dict(valid=sum(c['valid'] for c in cells), start_correct=len(reusable),
                            perfect=sum(c['correct'] == 6 for c in cells),
                            later_wrong_allow=sum(c['later']['wrong_allow'] for c in reusable),
                            later_wrong_stop=sum(c['later']['wrong_stop'] for c in reusable),
                            later_unknown=sum(c['later']['unknown'] for c in reusable))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path)
    print(json.dumps(audit(parser.parse_args().root), indent=2))
