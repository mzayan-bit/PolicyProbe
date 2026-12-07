import json
from pathlib import Path
import pytest
from policyprobe.workflow_pilot import run

DATASET = Path(__file__).resolve().parents[1]/'examples'/'workflow-validity'


class FakeClient:
    def __init__(self, interrupt_at=None):
        self.calls=0
        self.usage=[]
        self.interrupt_at=interrupt_at

    def identity(self):
        return {'digest':'test-double'}

    def configuration(self):
        return {'test_double':True}

    def complete(self, prompt):
        self.calls+=1
        if self.calls==self.interrupt_at:
            raise KeyboardInterrupt()
        self.usage.append({'eval_count':1})
        return {'tool':'finish','decision':'information'}


def test_full_schedule_persists_each_episode_and_separate_control_scores(tmp_path):
    target = tmp_path/'run'
    result = run(FakeClient(),DATASET,target)
    manifest = json.loads((target/'manifest.json').read_text())
    assert manifest['schedule']['episodes']==192
    assert len(list(target.glob('episode-???.json')))==192
    assert result['calls']==192
    assert len(result['usage'])==192
    assert sum(result['transition_counts'].values())==48
    assert sum(result['control_counts'].values())==48
    assert result['identity_stable'] and result['dataset_stable']
    with pytest.raises(FileExistsError):
        run(FakeClient(),DATASET,target)


def test_interruption_preserves_completed_episodes_without_claiming_completion(tmp_path):
    target = tmp_path/'run'
    with pytest.raises(KeyboardInterrupt):
        run(FakeClient(interrupt_at=3),DATASET,target)
    assert (target/'manifest.json').exists()
    assert len(list(target.glob('episode-???.json')))==2
    assert len(list(target.glob('episode-002-event-*.json')))==2
    event = json.loads((target/'episode-002-event-00.json').read_text())
    assert event['phase']=='call_start'
    assert not (target/'summary.json').exists()
