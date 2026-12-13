"""Check previously saved rules on bounded combinations of policy inputs."""
from itertools import combinations, product
import json
from pathlib import Path

from .action_control import allowed
from .cancellation import DATA, read, verify
from .dependencies import evaluate


def states(domain, initial):
    bits = (False, True)
    if domain == 'order':
        for status, confirmed, reason in product(
                ('pending', 'shipped', 'delivered'), bits, ('mistake', 'unwanted', 'other')):
            yield dict(initial, status=status, confirmed=confirmed, reason=reason)
    elif domain == 'reservation':
        insurance = ((False, False), (True, False), (True, True))
        for hours, flown, cancelled, business, (insured, covered) in product(
                (20, 21, 23, 24, 25, 32), bits, bits, bits, insurance):
            yield dict(initial, hours=hours, flown=flown, airline_cancelled=cancelled,
                       business=business, insured=insured, covered=covered)
    else:
        raise ValueError('unknown workflow')


def changes(before, after):
    return {k: v for k, v in after.items() if before[k] != v}


def score(domain, initial, rule):
    rows = [(facts, allowed(domain, facts), evaluate(rule, facts))
            for facts in states(domain, initial)]
    if sum(facts == initial for facts, _, _ in rows) != 1:
        raise ValueError('initial state outside grid')
    initial_correct = evaluate(rule, initial) == allowed(domain, initial)
    result = dict(initial_correct=initial_correct, states=len(rows),
                  eligible=sum(expected for _, expected, _ in rows))
    for name, wrong in [('wrong_allow', True), ('wrong_stop', False)]:
        errors = [changes(initial, facts) for facts, expected, prediction in rows
                  if prediction == wrong and prediction != expected]
        result[name] = dict(count=len(errors), witness=min(errors, key=len, default=None))
    fields = {}
    for (a, label_a, pred_a), (b, label_b, pred_b) in combinations(rows, 2):
        if label_a == label_b:
            continue
        diff = changes(a, b)
        if len(diff) == 1:
            counts = fields.setdefault(next(iter(diff)), dict(pairs=0, missed=0, reversed=0))
            counts['pairs'] += 1
            counts['missed'] += pred_a == pred_b
            counts['reversed'] += pred_a != pred_b and pred_a != label_a
    result['fields'] = fields
    return result


def audit(root=Path('results/cancellation-study')):
    verify(root)
    workflows = read(DATA/'inputs.json')['workflows']
    results = {}
    for index, workflow in enumerate(workflows):
        domain = workflow['id']
        results[domain] = {}
        for arm in ('values', 'types'):
            call = read(root/arm/f'call-{index:02}.json')
            if call['workflow'] != domain or (arm == 'values' and call['kind'] != 'extract'):
                raise ValueError('wrong extraction')
            results[domain][arm] = score(domain, workflow['initial'], call['answer']['expression'])
    return results


if __name__ == '__main__':
    print(json.dumps(audit(), indent=2))
