import json
from policyprobe.input_check import check


class CopyClient:
    model = 'double'
    def __init__(self):
        self.calls, self.usage = 0, []
    def identity(self):
        return {'digest': 'abc'}
    def configuration(self):
        return {}
    def complete(self, prompt):
        self.calls += 1
        return json.loads(prompt.split('\n')[-1])


def test_copy_check_and_cost():
    result = check(CopyClient())
    assert result['correct'] == result['calls'] == 4
    assert result['identity_stable']


def test_wrong_types_and_transport_errors_remain_failures():
    class Wrong(CopyClient):
        def complete(self, prompt):
            result = super().complete(prompt)
            if self.calls == 1:
                raise ConnectionError('offline')
            result['age'] = str(result['age'])
            return result
    result = check(Wrong())
    assert result['correct'] == 0 and result['calls'] == 4
    assert result['rows'][0]['error'] == 'offline'
