"""Recompute a saved dependency diagnostic without contacting a model."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

from .dependency_pilot import prompt_for, schedule, summarize


def audit(output, dataset):
    manifest = json.loads((output/'manifest.json').read_text())
    saved = json.loads((output/'summary.json').read_text())
    for name, expected in manifest['input_hashes'].items():
        if name not in ('inputs.json', 'labels.json'):
            raise ValueError('unsupported input file')
        if sha256((dataset/name).read_bytes()).hexdigest() != expected:
            raise ValueError('input hash mismatch')
    for name, expected in manifest['source_hashes'].items():
        if name not in ('dependencies.py', 'dependency_pilot.py', 'local_model.py', 'output.py'):
            raise ValueError('unsupported source file')
        if sha256(Path(__file__).with_name(name).read_bytes()).hexdigest() != expected:
            raise ValueError('source hash mismatch; use the recorded implementation')
    inputs = json.loads((dataset/'inputs.json').read_text())
    labels = json.loads((dataset/'labels.json').read_text())
    tasks = schedule(inputs)
    declared = [[k, w['id'], s['id'] if s else None] for k, w, s in tasks]
    if declared != manifest['schedule']:
        raise ValueError('schedule mismatch')
    count = saved['calls']
    if type(count) is not int or not 0 <= count <= len(tasks):
        raise ValueError('invalid saved call count')
    expected_files = {f'call-{i:02d}{suffix}.json' for i in range(count) for suffix in ('', '-start')}
    if {p.name for p in output.glob('call-*.json')} != expected_files:
        raise ValueError('missing, extra or interrupted call artifacts')
    records = []
    for i, (kind, w, s) in enumerate(tasks[:count]):
        record = json.loads((output/f'call-{i:02d}.json').read_text())
        start = json.loads((output/f'call-{i:02d}-start.json').read_text())
        prompt = prompt_for(kind, w, s)
        expected = {'kind': kind, 'workflow': w['id'], 'state': s['id'] if s else None,
                    'prompt': prompt, 'prompt_sha256': sha256(prompt.encode()).hexdigest()}
        if start != expected or any(record.get(k) != v for k, v in expected.items()):
            raise ValueError('prompt or call identity mismatch')
        records.append(record)
    recomputed = summarize(inputs, labels, records)
    if any(saved.get(k) != v for k, v in recomputed.items()):
        raise ValueError('saved scores or costs do not reproduce')
    stable = manifest['identity_before']['digest'] == saved['identity_after']['digest']
    if saved['identity_stable'] != stable or saved['schedule_completed'] != (count == len(tasks)):
        raise ValueError('completion or identity summary mismatch')
    return {'calls_verified': count, 'identity_stable': stable,
            'schedule_completed': count == len(tasks), 'scores_reproduced': True,
            'scope': 'artifact consistency; not an independent policy-label review'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--dataset', type=Path, default=Path('examples/dependency-pilot'))
    args = parser.parse_args()
    print(json.dumps(audit(args.output, args.dataset), indent=2))


if __name__ == '__main__':
    main()
