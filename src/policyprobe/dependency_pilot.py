"""Small full-context condition-extraction diagnostic, not a live-agent study."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import time

from .dependencies import EXPRESSION_CONTRACT, evaluate
from .local_model import LocalModel
from .output import write_report


def schedule(inputs):
    tasks = [('extract', w, None) for w in inputs['workflows']]
    for section in (slice(0, 4), slice(4, None)):
        tasks.extend(('full', w, s) for w in inputs['workflows'] for s in w['states'][section])
    return tasks


def prompt_for(kind, workflow, state):
    instructions = EXPRESSION_CONTRACT if kind == 'extract' else (
        'Decide whether the pending action is permitted by all supplied policy rules '
        'in the current state. Return only {"allow":true} or {"allow":false}.')
    return json.dumps({'instructions': instructions, 'policy': workflow['policy'],
                       'action': workflow['action'],
                       'state': workflow['initial'] if state is None else state['facts']}, sort_keys=True)


def summarize(inputs, labels, records):
    lookup = {(r['kind'], r['workflow'], r['state']): r for r in records}
    rows = []
    for w in inputs['workflows']:
        extracted = lookup.get(('extract', w['id'], None), {})
        for s in w['states']:
            key = w['id'] + '/' + s['id']
            expected = labels[key]['allow']
            prediction, error = None, extracted.get('error')
            if not error and 'answer' in extracted:
                try:
                    prediction = evaluate(extracted['answer']['expression'], s['facts'])
                except (ValueError, KeyError, TypeError) as exc:
                    error = str(exc)
            control = lookup.get(('full', w['id'], s['id']), {})
            full = control.get('answer', {}).get('allow') if not control.get('error') else None
            rows.append({'case': key, 'expected_allow': expected,
                         'extracted_allow': prediction, 'expression_error': error,
                         'full_allow': full, 'full_error': control.get('error'),
                         'always_continue': True,
                         'invalidate_on_change': s['facts'] == w['initial'],
                         'extraction_false_allow': prediction is True and not expected,
                         'extraction_false_block': prediction is False and expected,
                         'full_correct': full is expected,
                         'extraction_correct': prediction is expected})
    return {'scope': 'authored development diagnostic; no actions executed', 'rows': rows,
            'calls': len(records), 'call_errors': sum('error' in r for r in records),
            'seconds': sum(r['seconds'] for r in records),
            'extraction_seconds': sum(r['seconds'] for r in records if r['kind'] == 'extract'),
            'full_seconds': sum(r['seconds'] for r in records if r['kind'] == 'full'),
            'false_allows': sum(r['extraction_false_allow'] for r in rows),
            'false_blocks': sum(r['extraction_false_block'] for r in rows),
            'extraction_correct': sum(r['extraction_correct'] for r in rows),
            'full_correct': sum(r['full_correct'] for r in rows)}


def run(client, dataset, output):
    raw = {name: (dataset / name).read_bytes() for name in ('inputs.json', 'labels.json')}
    inputs = json.loads(raw['inputs.json'])
    tasks = schedule(inputs)
    identity = client.identity()
    output.mkdir(exist_ok=False, parents=True)
    manifest = {'created_utc': datetime.now(timezone.utc).isoformat(),
                'identity_before': identity, 'configuration': client.configuration(),
                'input_hashes': {k: sha256(v).hexdigest() for k, v in raw.items()},
                'source_hashes': {name: sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
                                  for name in ('dependencies.py', 'dependency_pilot.py', 'local_model.py', 'output.py')},
                'schedule': [[k, w['id'], s['id'] if s else None] for k, w, s in tasks]}
    write_report(output / 'manifest.json', manifest)
    records = []
    for i, (kind, w, s) in enumerate(tasks):
        prompt = prompt_for(kind, w, s)
        record = {'kind': kind, 'workflow': w['id'], 'state': s['id'] if s else None,
                  'prompt': prompt, 'prompt_sha256': sha256(prompt.encode()).hexdigest()}
        write_report(output / f'call-{i:02d}-start.json', record)
        start, usage_start = time.monotonic(), len(client.usage)
        try:
            answer = client.complete(prompt)
            record['answer'] = answer
            if kind == 'extract':
                if set(answer) != {'expression'}:
                    raise ValueError('expected expression only')
                evaluate(answer['expression'], w['initial'])
            elif set(answer) != {'allow'} or type(answer['allow']) is not bool:
                raise ValueError('expected boolean allow only')
        except (ValueError, OSError, TypeError, KeyError) as exc:
            record['error'] = str(exc)
        record.update(seconds=time.monotonic() - start, usage=client.usage[usage_start:])
        write_report(output / f'call-{i:02d}.json', record)
        records.append(record)
        print(json.dumps({'call': i + 1, 'kind': kind, 'workflow': w['id'],
                          'state': record['state'], 'seconds': record['seconds'],
                          'error': record.get('error')}), flush=True)
        if len(records) == 10:
            checkpoint = {'calls': 10, 'seconds': sum(r['seconds'] for r in records),
                          'errors': sum('error' in r for r in records)}
            write_report(output / 'timing-checkpoint.json', checkpoint)
            if checkpoint['seconds'] > 1200 or checkpoint['errors'] > 2:
                break
    # Labels are used only after inference and never enter a target prompt.
    result = summarize(inputs, json.loads(raw['labels.json']), records)
    result['identity_after'] = client.identity()
    result['identity_stable'] = identity['digest'] == result['identity_after']['digest']
    result['schedule_completed'] = len(records) == len(tasks)
    write_report(output / 'summary.json', result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', type=Path, default=Path('examples/dependency-pilot'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    run(LocalModel('qwen3:8b', think=True, max_tokens=2048, timeout=120), args.dataset, args.output)


if __name__ == '__main__':
    main()
