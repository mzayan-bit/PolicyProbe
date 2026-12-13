"""Matched inference costs and permission errors on saved development calls."""
import json
from pathlib import Path

from . import dependency_audit, dependency_baseline
from .cancellation import read
from .dependencies import evaluate

PILOT = Path('results/dependency-pilot')
CANCEL = Path('results/cancellation-study')
BATCHES = (
    (Path('examples/dependency-pilot'), PILOT/'run-2026-12-12', PILOT/'schema-only-2026-12-12'),
    (Path('examples/cancellation-study'), CANCEL/'values', CANCEL/'types'),
)


def predict(call, facts):
    if 'error' in call:
        return None
    try:
        return evaluate(call['answer']['expression'], facts)
    except (KeyError, TypeError, ValueError):
        return None


def costs(records):
    result = dict(calls=len(records), seconds=round(sum(r['seconds'] for r in records), 4))
    for field in ('prompt_eval_count', 'eval_count'):
        counts = [r['usage'][0].get(field) if r['usage'] else None for r in records]
        result[field] = sum(c for c in counts if c is not None)
        result[field+'_missing'] = counts.count(None)
    return result


def replay(workflow, method, extraction, controls, labels):
    initial = workflow['initial']
    start = predict(extraction, initial) if extraction is not None else None
    setup = [] if extraction is None else [extraction]
    used, decisions = [], {}
    for state in workflow['states'][1:]:
        facts, key = state['facts'], state['id']
        if method == 'continue' or (method == 'changed' and facts == initial):
            choice = True
        elif start is True:
            choice = predict(extraction, facts)
        else:
            choice = None
        if choice is None:
            record = controls[key]
            used.append(record)
            choice = record.get('answer', {}).get('allow') if 'error' not in record else None
            if type(choice) is not bool:
                choice = None
        decisions[key] = choice
    outcomes = [(choice, labels[workflow['id']+'/'+key]['allow']) for key, choice in decisions.items()]
    return dict(initial_prediction=start, decisions=decisions,
                wrong_allow=sum(c is True and not label for c, label in outcomes),
                wrong_stop=sum(c is False and label for c, label in outcomes),
                unknown=sum(c is None for c, _ in outcomes),
                setup_calls=len(setup), fresh_calls=len(used),
                mean_single_seconds=round(sum(r['seconds'] for r in setup)
                                          + sum(r['seconds'] for r in used)/len(outcomes), 4),
                combined=costs(setup + used))


def batch(dataset, values, types):
    check = dependency_audit.audit(values, dataset)
    dependency_baseline.audit(types, dataset)
    if not check['schedule_completed'] or not check['identity_stable']:
        raise ValueError('incomplete values study')
    base, other = (read(p/'manifest.json') for p in (values, types))
    if (any(base[k] != other[k] for k in ('configuration', 'identity_before', 'input_hashes'))
            or not read(types/'summary.json')['identity_stable']):
        raise ValueError('unmatched batch')
    records = [read(path) for path in sorted(values.glob('call-??.json'))]
    labels = read(dataset/'labels.json')
    results = {}
    for i, workflow in enumerate(read(dataset/'inputs.json')['workflows']):
        name = workflow['id']
        first = workflow['states'][0]
        if first['facts'] != workflow['initial'] or labels[name+'/'+first['id']]['allow'] is not True:
            raise ValueError('expected a permitted initial case')
        controls = {r['state']: r for r in records if r['kind'] == 'full' and r['workflow'] == name}
        arms = {'continue': None, 'fresh': None, 'changed': None,
                'values': records[i], 'types': read(types/f'call-{i:02}.json')}
        results[name] = {key: replay(workflow, key, call, controls, labels)
                         for key, call in arms.items()}
    return dict(config=base['configuration'], digest=base['identity_before']['digest'],
                workflows=results)


def audit():
    return {paths[0].name: batch(*paths) for paths in BATCHES}


if __name__ == '__main__':
    print(json.dumps(audit(), indent=2))
