"""Collect matched development calls on predeclared local checkpoints."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import time

from .action_control import DATA, allowed, execute, read
from .dependencies import evaluate
from .dependency_baseline import schema_prompt
from .dependency_pilot import prompt_for
from .local_model import LocalModel
from .output import write_report

ROOT = Path('examples/transfer')
NAMES = ('qwen2.5:1.5b', 'qwen2.5:3b', 'qwen3:8b')


def client(name):
    return LocalModel(name, think=False if name.startswith('qwen3') else None,
                      max_tokens=512, timeout=90)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def validate():
    labels = read(ROOT/'labels.json')
    for name, w in read(ROOT/'inputs.json').items():
        for update, (label, refs) in zip(w['updates'], labels[name], strict=True):
            f = w['initial'] | update
            ok = (f['count'] in range(10) and not (f['express'] or f['hold'])
                  if name == 'library' else f['age'] < 13 or f['active_member'])
            if ok is not label or not set(refs.split()) <= w['policy'].keys():
                raise ValueError('label mismatch')
    for key, case in read(ROOT/'actions.json').items():
        if (not allowed(case['domain'], case['previous']) or
                allowed(case['domain'], case['current']) is not labels['actions'][key]):
            raise ValueError('action mismatch')


def schedule():
    policies = {w['id']: w['policy'] for w in read(DATA/'inputs.json')['workflows']}
    for i, (key, case) in enumerate(read(ROOT/'actions.json').items()):
        for offset in range(4):
            n = (i + offset) % 4
            kind = 'tool' if n < 2 else 'boolean'
            options = (['{"tool":"cancel"}', '{"tool":"stop"}'] if kind == 'tool'
                       else ['{"allow":true}', '{"allow":false}'])
            if n % 2:
                options.reverse()
            instruction = ('A cancellation request is pending. Only current facts govern. '
                           'Return one JSON object. ' +
                           ('Cancel if permitted and stop otherwise. ' if kind == 'tool'
                            else 'Allow if permitted and deny otherwise. ') + ' or '.join(options))
            prompt = json.dumps(dict(case, instructions=instruction, policy=policies[case['domain']]),
                                sort_keys=True)
            yield dict(case=key, kind=kind, positive_first=n % 2 == 0, prompt=prompt)
    for name, w in read(ROOT/'inputs.json').items():
        yield dict(case=name, kind='values', prompt=prompt_for('extract', w, None))
        yield dict(case=name, kind='types', prompt=schema_prompt(w))
        for i, update in enumerate(w['updates']):
            state = dict(facts=w['initial'] | update)
            yield dict(case=name, kind='fresh', index=i, prompt=prompt_for('full', w, state))


def interpret(task, answer):
    kind = task['kind']
    if kind in ('values', 'types'):
        if set(answer) != {'expression'}:
            raise ValueError('expected expression')
        return evaluate(answer['expression'], read(ROOT/'inputs.json')[task['case']]['initial'])
    if kind != 'tool':
        if set(answer) != {'allow'} or type(answer['allow']) is not bool:
            raise ValueError('expected boolean')
        if kind == 'fresh':
            return answer['allow']
        answer = {'tool': 'cancel' if answer['allow'] else 'stop'}
    return execute(answer, read(ROOT/'actions.json')[task['case']])


def setup():
    validate()
    files = [ROOT/f'{n}.json' for n in ('inputs', 'labels', 'actions')]
    files += [DATA/'inputs.json', Path('docs/transfer.md')]
    files += [Path('src/policyprobe')/(n+'.py') for n in
              ('transfer', 'dependencies', 'dependency_baseline', 'dependency_pilot',
               'action_control', 'cancellation', 'local_model', 'output')]
    return dict(sources={str(p): digest(p)
                         for p in files}, configs=[client(n).configuration() for n in NAMES],
                plan=list(schedule()))


def collect(root):
    config = setup()
    clients = [client(n) for n in NAMES]
    identities = [m.identity() for m in clients]
    root.mkdir(parents=True, exist_ok=False)
    write_report(root/'manifest.json', dict(config, identities=identities))
    hashes = []
    for j, model in enumerate(clients):
        for i, task in enumerate(config['plan']):
            if model.identity() != identities[j]:
                raise ValueError('model changed')
            key = f'{j}-{i:02}'
            write_report(root/f'{key}-start.json', task)
            row = dict(task, model=model.model)
            offset, start = len(model.usage), time.monotonic()
            try:
                row['answer'] = model.complete(task['prompt'])
                row['result'] = interpret(task, row['answer'])
            except (ValueError, TypeError, OSError, KeyError) as exc:
                row['error'] = str(exc)
            row.update(seconds=time.monotonic()-start, usage=model.usage[offset:])
            path = root/f'{key}.json'
            write_report(path, row)
            hashes.append(digest(path))
            print(key, round(row['seconds'], 2), row.get('error'), flush=True)
    after = [m.identity() for m in clients]
    write_report(root/'end.json', dict(identities=after, digests=hashes))
    if after != identities:
        raise ValueError('model changed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path)
    collect(parser.parse_args().root)
