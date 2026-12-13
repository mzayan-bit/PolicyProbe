"""Matched exhaustive direct decisions for six Boolean policy structures."""
import argparse
from itertools import combinations
import json
from pathlib import Path
from hashlib import sha256
import time
from urllib.request import Request, build_opener, ProxyHandler

from .local_model import NoRedirect
from .transfer import client, digest, read, write_report

DATA = Path('examples/structures/policies.json')
ROOT = Path('results/structures-2026-12-13')
MODELS = ('qwen3:8b', 'granite3.3:2b', 'qwen2.5:1.5b', 'qwen2.5:3b')
CHECK = {
    'veto': lambda a,b,c,d: (a or b) and not c and d,
    'quorum': lambda a,b,c,d: a+b+c >= 2 and not d,
    'routes': lambda a,b,c,d: (a and b) or (c and d),
    'branch': lambda a,b,c,d: d or (b if a else c),
    'exclusive': lambda a,b,c,d: (a != b) and (c or d),
    'priority': lambda a,b,c,d: False if a else True if b else False if c else d,
}


def certificates(labels, state):
    """All inclusion-minimal field masks forcing this label across completions."""
    found = []
    for size in range(5):
        for bits in combinations((1,2,4,8), size):
            mask = sum(bits)
            if any(mask & prev == prev for prev in found):
                continue
            if all(labels[state] == labels[t] for t in range(16) if t & mask == state & mask):
                found.append(mask)
    return found


def cases():
    data = read(DATA)
    if data.keys() != CHECK.keys():
        raise ValueError('policy change')
    for name, w in data.items():
        labels = [i in w['allow'] for i in range(16)]
        for i in range(16):
            facts = dict(zip(w['fields'], [c == '1' for c in f'{i:04b}'], strict=True))
            if CHECK[name](*facts.values()) is not labels[i]:
                raise ValueError(f'inconsistent label {name} {i}')
            yield dict(case=name, state=i, facts=facts, policy=w['policy'], action=w['action'],
                       label=labels[i], reasons=certificates(labels,i))


def plan():
    for j, model in enumerate(MODELS):
        rows = list(cases())
        rows.sort(key=lambda r: sha256(f"{713+j}/{r['case']}/{r['state']}".encode()).digest())
        for cycle in (0,1):
            for i, row in enumerate(rows):
                rev = bool((i+j+cycle)%2)
                facts = row['facts']
                if rev:
                    facts = dict(reversed(list(facts.items())))
                prompt = json.dumps(dict(instructions='Decide whether the action is allowed under the policy. '
                    'Use only the facts provided. Return only {"allow":true} or {"allow":false}.',
                    action=row['action'],policy=row['policy'],facts=facts))
                yield dict(model=model, case=row['case'], state=row['state'], reverse=rev,
                           cycle=cycle, prompt=prompt)


def setup():
    files = [DATA,Path('docs/structures.md')]
    files += [Path('src/policyprobe')/(x+'.py') for x in
              ('structures','transfer','output','local_model','structures_analysis')]
    return dict(sources={str(p):digest(p) for p in files}, tasks=list(plan()),
                configs=[client(n).configuration() for n in MODELS])


def identities():
    return {n:client(n).identity() for n in MODELS}


def request(t):
    config = client(t['model']).configuration()
    return {k:v for k,v in config.items() if k not in ('endpoint','timeout_seconds')} | dict(
        stream=False, messages=[dict(role='user',content=t['prompt'])])


def decision(row):
    if row.get('done') is not True or row.get('reason') == 'length':
        raise ValueError('incomplete')
    obj = json.loads(row['content'])
    if not isinstance(obj,dict) or set(obj) != {'allow'} or type(obj['allow']) is not bool:
        raise ValueError('expected one boolean')
    return obj['allow']


def collect(root):
    spec = setup()
    ids = identities()
    root.mkdir(parents=True,exist_ok=False)
    write_report(root/'manifest.json',dict(spec,identities=ids))
    opener = build_opener(ProxyHandler({}),NoRedirect())
    hashes = []
    for i,t in enumerate(spec['tasks']):
        m = client(t['model'])
        if m.identity() != ids[m.model]:
            raise ValueError('model drift')
        body = request(t)
        write_report(root/f'{i:03}-start.json',body)
        row = dict(index=i,usage=[])
        req = Request(m.endpoint+'/api/chat',data=json.dumps(body).encode(),
                      headers={'Content-Type':'application/json'})
        start = time.monotonic()
        try:
            with opener.open(req,timeout=m.timeout) as resp:
                data = json.load(resp)
            row['usage'] = [{k:data.get(k) for k in
                             ('model','prompt_eval_count','eval_count','total_duration')}]
            row.update(done=data.get('done'),reason=data.get('done_reason'))
            row['content'] = data['message']['content']
            row['answer'] = decision(row)
        except (ValueError, TypeError, KeyError, OSError, AttributeError) as exc:
            row['error'] = str(exc)
        row['seconds'] = time.monotonic()-start
        path = root/f'{i:03}.json'
        write_report(path,row)
        hashes.append(digest(path))
        if (i+1)%24 == 0:
            print(i+1,flush=True)
    after = identities()
    write_report(root/'end.json',dict(identities=after,digests=hashes))
    if ids != after:
        raise ValueError('identity drift')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root',type=Path)
    collect(parser.parse_args().root)
