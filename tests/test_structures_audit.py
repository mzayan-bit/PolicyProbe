import pytest

from policyprobe.structures import ROOT, read
from policyprobe.structures_audit import audit, verify_response
from policyprobe.structures_sensitivity import sensitivity


def test_structures_replay():
    data = audit()
    assert data == read(ROOT/'summary.json')
    bounds = sensitivity()
    assert bounds == read(ROOT/'sensitivity.json')
    assert bounds['lower']['gap'] <= data['overall']['primary']['gap'] <= bounds['upper']['gap']
    assert sum(bounds['error_counts'].values()) == data['overall']['unknown']
    assert sum(sum(pair) for pair in bounds['unknowns'].values()) == data['overall']['unknown']


def test_strict_response_validation():
    row = dict(index=0,seconds=1,usage=[dict(model='test')],answer=1)
    with pytest.raises(ValueError,match='answer'):
        verify_response(dict(model='test'),row,0,lambda t,r:True)
    with pytest.raises(ValueError,match='index'):
        verify_response(dict(model='test'),row,1,lambda t,r:True)
