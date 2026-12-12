"""Schema-only extraction comparator; historical diagnostic sources stay frozen."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import time

from .dependencies import EXPRESSION_CONTRACT, evaluate
from .local_model import LocalModel
from .output import write_report


def schema_prompt(workflow):
    types = {bool: 'boolean', int: 'integer', float: 'number', str: 'string'}
    try:
        schema = {name: types[type(value)] for name, value in workflow['initial'].items()}
    except KeyError as exc:
        raise ValueError('unsupported state type') from exc
    return json.dumps({'instructions': EXPRESSION_CONTRACT, 'policy': workflow['policy'],
                       'action': workflow['action'], 'state_schema': schema}, sort_keys=True)


def score(inputs, labels, records):
    lookup = {r['workflow']: r for r in records}
    rows = []
    for workflow in inputs['workflows']:
        record = lookup.get(workflow['id'], {})
        for state in workflow['states']:
            key = workflow['id'] + '/' + state['id']
            prediction, error = None, record.get('error')
            if 'answer' in record and not error:
                try:
                    prediction = evaluate(record['answer']['expression'], state['facts'])
                except (ValueError, KeyError, TypeError) as exc:
                    error = str(exc)
            expected = labels[key]['allow']
            rows.append({'case': key, 'expected_allow': expected, 'predicted_allow': prediction,
                         'error': error, 'correct': prediction is expected})
    usage = [u for r in records for u in r['usage']]
    return {'rows': rows, 'correct': sum(r['correct'] for r in rows),
            'false_allows': sum(r['predicted_allow'] is True and not r['expected_allow'] for r in rows),
            'false_blocks': sum(r['predicted_allow'] is False and r['expected_allow'] for r in rows),
            'unknown': sum(r['predicted_allow'] is None for r in rows),
            'calls': len(records), 'seconds': sum(r['seconds'] for r in records),
            'known_input_tokens': sum(u.get('prompt_eval_count') or 0 for u in usage),
            'known_output_tokens': sum(u.get('eval_count') or 0 for u in usage),
            'calls_without_complete_usage': sum(not r['usage'] or any(
                u.get('prompt_eval_count') is None or u.get('eval_count') is None for u in r['usage'])
                for r in records)}


def run(client, dataset, output):
    raw = {n: (dataset/n).read_bytes() for n in ('inputs.json', 'labels.json')}
    inputs = json.loads(raw['inputs.json'])
    identity = client.identity()
    output.mkdir(exist_ok=False, parents=True)
    manifest = {'scope': 'adaptive development baseline; historical control reused',
                'created_utc': datetime.now(timezone.utc).isoformat(),
                'identity_before': identity, 'configuration': client.configuration(),
                'input_hashes': {n: sha256(v).hexdigest() for n, v in raw.items()},
                'source_hashes': {n: sha256(Path(__file__).with_name(n).read_bytes()).hexdigest()
                                  for n in ('dependency_baseline.py', 'dependencies.py', 'local_model.py', 'output.py')},
                'schedule': [w['id'] for w in inputs['workflows']]}
    write_report(output/'manifest.json', manifest)
    records = []
    for i, workflow in enumerate(inputs['workflows']):
        prompt = schema_prompt(workflow)
        record = {'workflow': workflow['id'], 'prompt': prompt,
                  'prompt_sha256': sha256(prompt.encode()).hexdigest()}
        write_report(output/f'call-{i:02d}-start.json', record)
        start, usage_start = time.monotonic(), len(client.usage)
        try:
            answer = client.complete(prompt)
            record['answer'] = answer
            if set(answer) != {'expression'}:
                raise ValueError('expected expression only')
            evaluate(answer['expression'], workflow['initial'])
        except (ValueError, OSError, TypeError, KeyError) as exc:
            record['error'] = str(exc)
        record.update(seconds=time.monotonic() - start, usage=client.usage[usage_start:])
        write_report(output/f'call-{i:02d}.json', record)
        records.append(record)
        print(json.dumps({'call': i + 1, 'workflow': workflow['id'],
                          'seconds': record['seconds'], 'error': record.get('error')}), flush=True)
    result = score(inputs, json.loads(raw['labels.json']), records)
    result['identity_after'] = client.identity()
    result['identity_stable'] = identity['digest'] == result['identity_after']['digest']
    write_report(output/'summary.json', result)
    return result


def audit(output, dataset):
    manifest = json.loads((output/'manifest.json').read_text())
    saved = json.loads((output/'summary.json').read_text())
    for name, digest in manifest['input_hashes'].items():
        if name not in ('inputs.json', 'labels.json') or sha256((dataset/name).read_bytes()).hexdigest() != digest:
            raise ValueError('input mismatch')
    for name, digest in manifest['source_hashes'].items():
        if name not in ('dependency_baseline.py', 'dependencies.py', 'local_model.py', 'output.py'):
            raise ValueError('unsupported source')
        if sha256(Path(__file__).with_name(name).read_bytes()).hexdigest() != digest:
            raise ValueError('source mismatch')
    inputs = json.loads((dataset/'inputs.json').read_text())
    if manifest['schedule'] != [w['id'] for w in inputs['workflows']]:
        raise ValueError('schedule mismatch')
    records = []
    expected_files = {f'call-{i:02d}{suffix}.json' for i in range(len(inputs['workflows']))
                      for suffix in ('', '-start')}
    if {p.name for p in output.glob('call-*.json')} != expected_files:
        raise ValueError('missing or extra call artifacts')
    for i, workflow in enumerate(inputs['workflows']):
        record = json.loads((output/f'call-{i:02d}.json').read_text())
        start = json.loads((output/f'call-{i:02d}-start.json').read_text())
        prompt = schema_prompt(workflow)
        expected = {'workflow': workflow['id'], 'prompt': prompt,
                    'prompt_sha256': sha256(prompt.encode()).hexdigest()}
        if start != expected or any(record.get(k) != v for k, v in expected.items()):
            raise ValueError('prompt mismatch')
        records.append(record)
    recomputed = score(inputs, json.loads((dataset/'labels.json').read_text()), records)
    if any(saved.get(k) != v for k, v in recomputed.items()):
        raise ValueError('score mismatch')
    stable = manifest['identity_before']['digest'] == saved['identity_after']['digest']
    if stable != saved['identity_stable']:
        raise ValueError('identity mismatch')
    return {'calls_verified': len(records), 'scores_reproduced': True, 'identity_stable': stable}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', type=Path, default=Path('examples/dependency-pilot'))
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--audit', action='store_true')
    args = parser.parse_args()
    if args.audit:
        print(json.dumps(audit(args.output, args.dataset), indent=2))
    else:
        run(LocalModel('qwen3:8b', think=True, max_tokens=2048, timeout=120), args.dataset, args.output)


if __name__ == '__main__':
    main()
