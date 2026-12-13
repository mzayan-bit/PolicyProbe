"""Frozen local experiment on overlapping and isolated policy conditions."""
import argparse
import json
from itertools import combinations
from pathlib import Path
import time
from urllib.request import Request, build_opener, ProxyHandler

from .dependency_baseline import schema_prompt
from .dependency_pilot import prompt_for
from .local_model import NoRedirect
from .replication import MODELS, body, client, decode, digest, read, write_report

DATA = Path('examples/masking/tasks.json')
RUN = Path('results/masking-2026-12-13')
CHECKS = {
    'room': lambda n,t,h: n >= 4 and t <= 90 and h >= 2,
    'badge': lambda n,h,e: n >= 10 or h >= 40 or e >= 2,
    'print': lambda p,c,b: not (p > 80 or c > 3 or b < 5),
    'priority': lambda w,u,r: w >= 60 or u >= 20 or r < 15,
    'parcel': lambda l,w,h: l < 60 and w < 40 and h < 30,
    'waiver': lambda a,c,s: a < 18 or c >= 6 or s >= 3,
}
SINGLE = [1, 2, 4]
DOUBLE = [3, 5, 6]
SUITES = dict(anchor=[[0]], isolated=[[0]+SINGLE], overlap=[[0]+DOUBLE],
              random=[[0,*p] for p in combinations(range(1,8), 3)], full=[list(range(8))])


def fixtures():
    for name, spec in read(DATA).items():
        fields = spec['fields']
        labels = [c == '1' for c in spec['labels']]
        if len(fields) != 3 or any(len(set(v)) != 4 for v in fields.values()):
            raise ValueError('invalid field design')
        def states(offset):
            return [{k:v[offset+int(b)] for (k,v), b in zip(fields.items(), f'{i:03b}', strict=True)}
                    for i in range(8)]
        near, far = states(0), states(2)
        for group in (near, far):
            if [CHECKS[name](*s.values()) for s in group] != labels:
                raise ValueError('label disagreement')
        yield name, dict(policy=spec['policy'], action=spec['action'], initial=near[0],
                         near=near, far=far, labels=labels)


def tasks():
    for j, model in enumerate(MODELS):
        for i, (name, w) in enumerate(fixtures()):
            arms = [('values', prompt_for('extract', w, None)), ('types', schema_prompt(w))]
            if (i+j) % 2:
                arms.reverse()
            for k, prompt in arms:
                yield dict(model=model, case=name, kind=k, format='restricted', prompt=prompt)
            for n in range(8):
                mask = (n+i+4*j) % 8
                prompt = prompt_for('full', w, dict(facts=w['near'][mask]))
                yield dict(model=model, case=name, kind='fresh', mask=mask, format='plain', prompt=prompt)


def spec():
    files = [DATA, Path('docs/masking.md')]
    files += [Path('src/policyprobe')/(k+'.py') for k in
              ('masking','replication','transfer','structured','dependencies','dependency_pilot',
               'dependency_baseline','output','local_model')]
    return dict(sources={str(p):digest(p) for p in files}, plan=list(tasks()), suites=SUITES,
                configs=[client(m).configuration() for m in MODELS])


def collect(root):
    setup, cases = spec(), dict(fixtures())
    ids = {m: client(m).identity() for m in MODELS}
    root.mkdir(parents=True, exist_ok=False)
    write_report(root/'manifest.json', dict(setup, identities=ids))
    opener = build_opener(ProxyHandler({}), NoRedirect())
    hashes = []
    for i, task in enumerate(setup['plan']):
        m = client(task['model'])
        if m.identity() != ids[m.model]:
            raise ValueError('model drift')
        w = cases[task['case']]
        request = body(task, w)
        write_report(root/f'{i:03}-start.json', request)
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
        path = root/f'{i:03}.json'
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
