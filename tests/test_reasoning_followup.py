from pathlib import Path
from policyprobe.reasoning_followup import run


class Unavailable:
    def __init__(self): self.calls,self.usage = 0,[]
    def identity(self): return {'digest':'double'}
    def configuration(self): return {'model':'double'}
    def complete(self,prompt):
        self.calls += 1
        raise ConnectionError('offline')


def test_frozen_followup_retains_all_failed_attempts_and_order():
    result = run(Unavailable(),Path(__file__).parents[1]/'examples/development-pairs')
    assert result['calls'] == 40
    assert len(result['rows']) == 20
    assert len({r['case_id'] for r in result['rows']}) == 10
    assert all(r['pair']['verdict']['status']=='incomplete' for r in result['rows'])
    assert result['rows'][0]['execution_order'] == ['before','after']
    assert result['rows'][10]['execution_order'] == ['after','before']
