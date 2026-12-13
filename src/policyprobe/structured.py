"""Constrained extraction diagnostic, isolated from the prior client."""
import argparse
import json
from pathlib import Path
import time
from urllib.request import Request, build_opener, ProxyHandler

from .local_model import NoRedirect
from .transfer import ROOT, NAMES, client, digest, interpret, read, setup, write_report

RUN = Path('results/transfer-2026-12-13')
OPS = ['eq', 'ne', 'lt', 'le', 'gt', 'ge']


def obj(**fields):
    return dict(type='object', properties=fields, required=list(fields), additionalProperties=False)


def schema(case):
    fields = list(read(ROOT/'inputs.json')[case]['initial'])
    term = obj(op=dict(enum=OPS), left=obj(field=dict(enum=fields)),
               right=obj(literal=dict(anyOf=[dict(type=t) for t in ('integer', 'boolean', 'string')])))
    return obj(expression=obj(op=dict(enum=['all', 'any']),
                              args=dict(type='array', items=term, minItems=1, maxItems=6)))


def check(task, answer):
    expr = answer['expression']
    if (set(expr) != {'op', 'args'} or expr['op'] not in ('all', 'any')
            or not isinstance(expr['args'], list) or not 1 <= len(expr['args']) <= 6):
        raise ValueError('group shape')
    for term in expr['args']:
        if (term['op'] not in OPS or set(term['left']) != {'field'}
                or set(term['right']) != {'literal'}
                or type(term['right']['literal']) not in (str, bool, int)):
            raise ValueError('term shape')
    return interpret(task, answer)


def manifest():
    prior = read(RUN/'manifest.json')
    if prior != dict(setup(), identities=prior['identities']):
        raise ValueError('prior study changed')
    paths = [Path('src/policyprobe/structured.py'), Path('docs/structured.md'), RUN/'manifest.json']
    return dict(sources={str(p): digest(p) for p in paths}, identities=prior['identities'],
                configs=prior['configs'], plan=[dict(t, schema=schema(t['case']))
                for t in prior['plan'] if t['kind'] in ('types', 'values')])


def request_body(model, task):
    body = dict(model=model.model, stream=False, format=task['schema'],
                messages=[dict(role='user', content=task['prompt'])],
                options=model.configuration()['options'])
    if model.think is not None:
        body['think'] = model.think
    return body


def collect(root):
    spec = manifest()
    root.mkdir(parents=True, exist_ok=False)
    write_report(root/'manifest.json', spec)
    hashes = []
    opener = build_opener(ProxyHandler({}), NoRedirect())
    for j, name in enumerate(NAMES):
        model = client(name)
        for i, task in enumerate(spec['plan']):
            if model.identity() != spec['identities'][j]:
                raise ValueError('identity mismatch')
            body = request_body(model, task)
            key = f'{j}-{i}'
            write_report(root/f'{key}-start.json', body)
            row = dict(model=name, case=task['case'], kind=task['kind'], usage=[])
            req = Request(model.endpoint+'/api/chat', data=json.dumps(body).encode(),
                          headers={'Content-Type': 'application/json'})
            start = time.monotonic()
            try:
                with opener.open(req, timeout=model.timeout) as response:
                    payload = json.load(response)
                row['usage'] = [{k: payload.get(k) for k in
                                 ('model', 'prompt_eval_count', 'eval_count', 'total_duration')}]
                row['done_reason'] = payload.get('done_reason')
                row['content'] = payload['message']['content']
                if payload.get('done') is not True or row['done_reason'] == 'length':
                    raise ValueError('incomplete')
                row['answer'] = json.loads(row['content'])
                row['result'] = check(task, row['answer'])
            except (ValueError, TypeError, OSError, KeyError) as exc:
                row['error'] = str(exc)
            row['seconds'] = time.monotonic()-start
            path = root/f'{key}.json'
            write_report(path, row)
            hashes.append(digest(path))
            print(key, round(row['seconds'], 2), row.get('error'), flush=True)
    after = [client(n).identity() for n in NAMES]
    write_report(root/'end.json', dict(identities=after, digests=hashes))
    if after != spec['identities']:
        raise ValueError('identity mismatch')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path)
    collect(parser.parse_args().root)
