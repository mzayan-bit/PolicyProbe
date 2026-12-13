"""Independent label, prime reason and endpoint checks for the mixed study."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
import json

import pytest

from policyprobe.structures import DATA, ROOT, MODELS, cases
from policyprobe.structures_analysis import analyze


def allowed(name, f):
    if name == 'veto':
        if f['suspended'] or not f['signed']:
            return False
        return f['day_ticket'] or f['member']
    if name == 'quorum':
        votes = [v for k, v in f.items() if k.endswith('_approved')]
        return not f['embargo'] and any(x and y for x, y in combinations(votes, 2))
    if name == 'routes':
        missing_course = not f['exam_passed'] or not f['project_submitted']
        missing_placement = not f['placement_complete'] or not f['supervisor_signed']
        return not (missing_course and missing_placement)
    if name == 'branch':
        if f['complimentary']:
            return True
        return f['local_voucher' if f['resident'] else 'travel_voucher']
    if name == 'exclusive':
        if not (f['email'] or f['phone']):
            return False
        return sum([f['courier'], f['pickup']]) == 1
    if name == 'priority':
        return next((verdict for key, verdict in [('closed', False), ('council_exception', True),
                                                ('reserved', False), ('fee_paid', True)]
                     if f[key]), False)
    raise AssertionError(name)


def reference():
    rows = {}
    for name, policy in json.loads(DATA.read_text()).items():
        fields = policy['fields']
        states = [dict(zip(fields, bits, strict=True)) for bits in product([False, True], repeat=4)]
        for index, f in enumerate(states):
            label = allowed(name, f)
            # A sufficient subset intersects the changed fields of every opposite-label state.
            differences = [{k for k in f if f[k] != other[k]} for other in states
                           if allowed(name, other) != label]
            sufficient = [set(group) for size in range(5) for group in combinations(fields, size)
                          if all(d.intersection(group) for d in differences)]
            minimal = [s for s in sufficient if not any(t < s for t in sufficient)]
            masks = sorted(sum(8 >> fields.index(k) for k in s) for s in minimal)
            rows[name, index] = dict(case=name, state=index, facts=f, label=label, reasons=masks)
    return rows


def test_named_field_oracle_and_all_minimal_reasons():
    expected = reference()
    assert len(expected) == 96
    assert sum(r['label'] for r in expected.values()) == 37
    for row in cases():
        oracle = expected.pop((row['case'], row['state']))
        assert row['facts'] == oracle['facts']
        assert row['label'] is oracle['label']
        assert sorted(row['reasons']) == oracle['reasons']
    assert not expected


def archived_rows():
    lookup = reference()
    actions = {w['action']: name for name, w in json.loads(DATA.read_text()).items()}
    for i in range(768):
        req = json.loads((ROOT/f'{i:03}-start.json').read_text())
        prompt = json.loads(req['messages'][0]['content'])
        key = actions[prompt['action']]
        r, = [v for (name, _), v in lookup.items() if name == key and prompt['facts'] == v['facts']]
        reverse = tuple(prompt['facts']) != tuple(r['facts'])
        if reverse:
            assert tuple(prompt['facts']) == tuple(reversed(r['facts']))
        response = json.loads((ROOT/f'{i:03}.json').read_text())
        answer = response.get('answer')
        if answer is not None:
            assert json.loads(response['content'])['allow'] is answer
        yield dict(r, answer=answer, model=req['model'], reverse=reverse)


def test_archived_contrasts_via_exact_per_row_weights():
    rows = list(archived_rows())
    assert len({(r['case'],r['state'],r['model'],r['reverse']) for r in rows}) == 768
    assert {r['model'] for r in rows} == set(MODELS)
    summary = analyze(rows)['overall']
    for method in ['primary', 'matched']:
        counts = Counter()
        correct = Counter()
        for r in rows:
            key = r['case'],r['model'],r['reverse'],r['label']
            length = min(m.bit_count() for m in r['reasons']) if method == 'matched' else 0
            bucket = key, length, len(r['reasons']) > 1
            counts[bucket] += 1
            correct[bucket] += r['answer'] is r['label']
        shared = [(key,k) for key,k,many in counts if many and counts[key,k,False]]
        weights = Counter(key for key,_ in shared)
        assert len(weights) == 6*4*2*2
        rates = [sum(Fraction(correct[key,k,m], counts[key,k,m]*weights[key]*len(weights))
                     for key,k in shared) for m in (False,True)]
        for metric, value in zip(['single','multiple','gap'], [*rates, rates[1]-rates[0]], strict=True):
            assert summary[method][metric] == pytest.approx(float(value), abs=1e-12)
