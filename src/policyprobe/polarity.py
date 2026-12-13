"""Exploratory crossover. All decoded results use the allow convention."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import time
from urllib.request import Request, build_opener, ProxyHandler

from .local_model import NoRedirect
from .structures import ROOT, client, digest, plan, read, request, write_report
from .structures_analysis import contrast, summary

OUT = Path('results/polarity-2026-12-14')
MODELS = ('qwen3:8b','qwen2.5:1.5b')


def tasks():
    original = list(plan())
    for j, model in enumerate(MODELS):
        group = [r for r in original if r['model']==model and not r['reverse']]
        group.sort(key=lambda r:sha256(f"{930+j}/{r['case']}/{r['state']}".encode()).digest())
        for cycle in (0,1):
            for i, t in enumerate(group):
                deny = bool((cycle+i+j)%2)
                prompt = t['prompt']
                if deny:
                    payload = json.loads(prompt)
                    payload['instructions'] = payload['instructions'].replace('action is allowed','action is denied').replace('"allow":','"deny":')
                    prompt = json.dumps(payload)
                yield dict(t,cycle=cycle,question='deny' if deny else 'allow',prompt=prompt)


def setup():
    prior = read(ROOT/'manifest.json')
    files = [ROOT/'manifest.json',Path('docs/polarity.md'),Path('src/policyprobe/polarity.py')]
    return dict(sources={str(p):digest(p) for p in files},tasks=list(tasks()),
                identities={m:prior['identities'][m] for m in MODELS},
                configs=[client(m).configuration() for m in MODELS])


def decision(row, question):
    if row.get('done') is not True or row.get('reason')=='length':
        raise ValueError('incomplete')
    obj = json.loads(row['content'])
    if not isinstance(obj,dict) or set(obj)!={question} or type(obj[question]) is not bool:
        raise ValueError('invalid answer')
    return obj[question] if question=='allow' else not obj[question]


def split(rows):
    by_label = {k:contrast([r for r in rows if r['label'] is v])
                for k,v in [('eligible',True),('ineligible',False)]}
    return dict(**by_label, interaction=by_label['eligible']['gap']-by_label['ineligible']['gap'],
                overall=summary(rows))


def analyze(rows):
    def reports(group):
        return {q:split([r for r in group if r['question']==q]) for q in ('allow','deny')}
    pairs = {}
    for r in rows:
        pairs.setdefault((r['model'],r['case'],r['state']),{})[r['question']] = r['answer']
    valid = [p for p in pairs.values() if None not in p.values()]
    repeated = [r for r in rows if r['question']=='allow' and r['answer'] is not None]
    return dict(overall=reports(rows), by_model={m:reports([r for r in rows if r['model']==m])
                for m in MODELS},valid_pairs=len(valid), flips=sum(p['allow']!=p['deny'] for p in valid),
                valid_repeats=len(repeated), repeat_flips=sum(r['previous']!=r['answer'] for r in repeated))


def collect(root):
    spec = setup()
    ids = spec['identities']
    if {m:client(m).identity() for m in MODELS} != ids:
        raise ValueError('different model')
    root.mkdir(parents=True,exist_ok=False)
    write_report(root/'manifest.json',spec)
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
            row['answer'] = decision(row,t['question'])
        except (ValueError, TypeError, KeyError, OSError, AttributeError) as exc:
            row['error'] = str(exc)
        row['seconds'] = time.monotonic()-start
        path = root/f'{i:03}.json'
        write_report(path,row)
        hashes.append(digest(path))
        if (i+1)%32==0:
            print(i+1,flush=True)
    after = {m:client(m).identity() for m in MODELS}
    write_report(root/'end.json',dict(identities=after,digests=hashes))
    if ids!=after:
        raise ValueError('identity drift')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('root',type=Path)
    collect(parser.parse_args().root)
