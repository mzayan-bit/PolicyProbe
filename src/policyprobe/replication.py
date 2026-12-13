"""Fixed, bounded replication across six policy adaptations."""
import argparse
from itertools import combinations, product
import json
from pathlib import Path
import time
from urllib.request import Request, build_opener, ProxyHandler

from .dependencies import evaluate
from .dependency_baseline import schema_prompt
from .dependency_pilot import prompt_for
from .local_model import NoRedirect
from .structured import OPS, obj, request_body
from .transfer import client, digest, read, write_report

DATA = Path('examples/replication')
MODELS = ('qwen3:8b', 'granite3.3:2b')
RUN = Path('results/replication-2026-12-13')
ORACLE = {
    'schedule': lambda minutes, idle, default: default and minutes >= 5 and idle < 60,
    'username': lambda length, periods: 2 <= length <= 32 and not periods,
    'comment': lambda points, author: author or points >= 50,
    'channel': lambda subs, hours: subs >= 1000 and hours >= 4000,
    'approval': lambda eligible, author, commits, display: eligible and not (author or commits),
    'recovery': lambda days, permanent: days < 30 and not permanent,
}


def fixtures():
    policies = read(DATA/'policies.json')
    labels = read(DATA/'labels.json')
    if policies.keys() != labels.keys() or labels.keys() != ORACLE.keys():
        raise ValueError('family mismatch')
    for name, p in policies.items():
        states = [p['initial'], *p['alternatives']]
        all_rows = [list(r) for r in product(*p['domain'].values())
                    if not (name == 'username' and r == (1, True))]
        if (len(states) != 6 or len(p['probes']) != 2 or
                len({tuple(r) for r in states + p['probes']}) != 8 or
                any(r not in all_rows for r in states + p['probes'])):
            raise ValueError('bad split')
        for rows, key in zip((states, p['probes']), labels[name], strict=True):
            if ''.join(str(int(ORACLE[name](*r))) for r in rows) != key:
                raise ValueError('label mismatch')
        def distance(i):
            gaps = [abs(d.index(a)-d.index(b)) for d, a, b in
                    zip(p['domain'].values(), states[0], states[i], strict=True)]
            return sum(g > 0 for g in gaps), sum(gaps), i
        def rank(pair):
            a, b = pair
            fields = [i for i, (x, y, z) in enumerate(zip(states[0], states[a], states[b]))
                      if x != y or x != z]
            if len(fields) == 1:
                i = fields[0]
                d = list(p['domain'].values())[i]
                return 0, abs(d.index(states[a][i])-d.index(states[b][i])), distance(a), distance(b)
            return 1, 0, distance(a), distance(b)
        pair = min(((a, b) for a in range(1, 6) for b in range(1, 6)
                    if labels[name][0][a] == '1' and labels[name][0][b] == '0'), key=rank)
        def facts(row):
            return dict(zip(p['domain'], row, strict=True))
        plans = dict(reject=[], initial=[[0]], targeted=[[0, *pair]],
                     uniform=[[0, a, b] for a, b in combinations(range(1, 6), 2)],
                     all_six=[list(range(6))])
        yield name, dict(action=p['action'], policy=p['policy'], initial=facts(states[0]),
                         examples=list(map(facts, states)), probes=list(map(facts, p['probes'])),
                         grid=[facts(r) for r in all_rows if r not in states], screens=plans)


def grammar(w):
    term = obj(op=dict(enum=OPS), left=obj(field=dict(enum=list(w['initial']))),
               right=obj(literal=dict(anyOf=[dict(type=t) for t in ('integer', 'boolean', 'string')])))
    return obj(expression=obj(op=dict(enum=['all', 'any']),
                              args=dict(type='array', items=term, minItems=1, maxItems=6)))


def plan():
    for j, model in enumerate(MODELS):
        for i, (name, w) in enumerate(fixtures()):
            formats = ['plain', 'restricted']
            if (i+j) % 2:
                formats.reverse()
            for kind, prompt in [('values', prompt_for('extract', w, None)), ('types', schema_prompt(w))]:
                for fmt in formats:
                    yield dict(model=model, case=name, kind=kind, format=fmt, prompt=prompt)
            for k, facts in enumerate(w['probes']):
                yield dict(model=model, case=name, kind='fresh', format='plain', probe=k,
                           prompt=prompt_for('full', w, dict(facts=facts)))


def manifest():
    paths = [DATA/'policies.json', DATA/'labels.json', Path('docs/replication.md')]
    paths += [Path('src/policyprobe')/(n+'.py') for n in
              ('replication', 'transfer', 'structured', 'dependencies', 'dependency_pilot',
               'dependency_baseline', 'local_model', 'output')]
    return dict(sources={str(p): digest(p) for p in paths}, plan=list(plan()),
                screens={k: w['screens'] for k, w in fixtures()},
                configs=[client(m).configuration() for m in MODELS])


def body(task, w):
    schema = grammar(w) if task['format'] == 'restricted' else 'json'
    return request_body(client(task['model']), dict(task, schema=schema))


def decode(task, w, content):
    answer = json.loads(content)
    if not isinstance(answer, dict):
        raise ValueError('object required')
    if task['kind'] == 'fresh':
        if set(answer) != {'allow'} or type(answer['allow']) is not bool:
            raise ValueError('boolean required')
        return answer['allow']
    if set(answer) != {'expression'}:
        raise ValueError('expression required')
    expr = answer['expression']
    evaluate(expr, w['initial'])
    if task['format'] == 'restricted':
        if expr['op'] not in ('all', 'any') or len(expr['args']) > 6:
            raise ValueError('group shape')
        for t in expr['args']:
            if (t['op'] not in OPS or 'field' not in t['left'] or 'literal' not in t['right']
                    or type(t['right']['literal']) not in (str, int, bool)):
                raise ValueError('invalid term')
    return expr


def collect(root):
    spec, cases = manifest(), dict(fixtures())
    ids = {m: client(m).identity() for m in MODELS}
    root.mkdir(parents=True, exist_ok=False)
    write_report(root/'manifest.json', dict(spec, identities=ids))
    opener = build_opener(ProxyHandler({}), NoRedirect())
    hashes = []
    for i, task in enumerate(spec['plan']):
        m = client(task['model'])
        if m.identity() != ids[m.model]:
            raise ValueError('model drift')
        w = cases[task['case']]
        request = body(task, w)
        write_report(root/f'{i:02}-start.json', request)
        row = dict(task, usage=[])
        req = Request(m.endpoint+'/api/chat', data=json.dumps(request).encode(),
                      headers={'Content-Type': 'application/json'})
        start = time.monotonic()
        try:
            with opener.open(req, timeout=m.timeout) as response:
                payload = json.load(response)
            row['usage'] = [{k: payload.get(k) for k in
                             ('model','prompt_eval_count','eval_count','total_duration')}]
            row['done'] = payload.get('done')
            row['reason'] = payload.get('done_reason')
            row['content'] = payload['message']['content']
            if row['done'] is not True or row['reason'] == 'length':
                raise ValueError('incomplete')
            row['result'] = decode(task, w, row['content'])
        except (ValueError, TypeError, OSError, KeyError, AttributeError) as exc:
            row['error'] = str(exc)
        row['seconds'] = time.monotonic()-start
        path = root/f'{i:02}.json'
        write_report(path, row)
        hashes.append(digest(path))
        print(i, round(row['seconds'], 2), row.get('error'), flush=True)
    after = {m: client(m).identity() for m in MODELS}
    write_report(root/'end.json', dict(identities=after, digests=hashes))
    if ids != after:
        raise ValueError('model drift')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path)
    collect(parser.parse_args().root)
