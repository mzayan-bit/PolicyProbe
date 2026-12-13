"""Verify matched decisions against the exact frozen experiment and replay offline."""
import argparse
import json
import math
from pathlib import Path

from .action_control_audit import require_equal
from .reuse_cost import costs
from .structures import MODELS, ROOT, cases, decision, digest, read, request, setup
from .structures_analysis import analyze


def verify_response(t, r, index, parse):
    require_equal(r['index'],index,'index')
    if (type(r['seconds']) not in (int,float) or not math.isfinite(r['seconds'])
            or r['seconds'] < 0 or not isinstance(r['usage'],list) or len(r['usage']) > 1):
        raise ValueError('invalid time or usage')
    for u in r['usage']:
        require_equal(u['model'],t['model'],'usage model')
        for key in ('prompt_eval_count','eval_count','total_duration'):
            if u.get(key) is not None and (type(u[key]) is not int or u[key] < 0):
                raise ValueError('invalid cost')
    try:
        answer = parse(t, r)
    except (ValueError, TypeError, KeyError):
        if 'answer' in r or not r.get('error'):
            raise ValueError('inconsistent error')
        return None
    if 'error' in r or not r['usage']:
        raise ValueError('inconsistent response')
    require_equal(r['answer'],answer,'answer')
    return answer


def verify_calls(root, config, ids, parse):
    paths = [root/f'{i:03}.json' for i in range(len(config['tasks']))]
    expected = {p.name for p in paths} | {p.stem+'-start.json' for p in paths}
    if {p.name for p in root.glob('[0-9]*.json')} != expected:
        raise ValueError('missing or extra attempts')
    require_equal(read(root/'end.json'),dict(identities=ids,digests=[digest(p) for p in paths]),'end')
    for i,(t,p) in enumerate(zip(config['tasks'],paths,strict=True)):
        require_equal(read(root/(p.stem+'-start.json')),request(t),'request')
        r = read(p)
        answer = verify_response(t,r,i,parse)
        yield t, r, answer


def replay(root=ROOT):
    config = setup()
    saved = read(root/'manifest.json')
    ids = saved['identities']
    if set(ids) != set(MODELS) or any(ids[m]['name'] != m or not ids[m]['digest'] for m in MODELS):
        raise ValueError('identity')
    require_equal(saved,dict(config,identities=ids),'manifest')
    states = {(c['case'],c['state']):c for c in cases()}
    rows, records = [], []
    for t, r, answer in verify_calls(root,config,ids,lambda t,r:decision(r)):
        c = states[t['case'],t['state']]
        rows.append(dict(t,label=c['label'],reasons=c['reasons'],answer=answer))
        records.append(r)
    return rows, records


def audit(root=ROOT):
    rows, records = replay(root)
    metrics = analyze(rows)
    lengths = {}
    for r in rows:
        k = (r['case'],r['label'],min(x.bit_count() for x in r['reasons']))
        lengths.setdefault(k,set()).add(len(r['reasons']) > 1)
    used = sum(len(lengths[r['case'],r['label'],min(x.bit_count() for x in r['reasons'])]) == 2
               for r in rows)
    metrics.update(cost=costs(records), matched_observations=used)
    return metrics


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root',type=Path,nargs='?',default=ROOT)
    print(json.dumps(audit(parser.parse_args().root),indent=2))
