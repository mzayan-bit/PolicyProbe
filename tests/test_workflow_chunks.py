from pathlib import Path
import json
import pytest
from policyprobe.workflow_chunks import initialize,run_chunk,locked

DATA=Path(__file__).resolve().parents[1]/'examples'/'workflow-validity'
PLAN=[{'episode_id':f'e{i}','case_id':'new-day-15','snapshot':'before','context':'full'} for i in range(3)]

class Client:
    def __init__(self,interrupt=False): self.calls=0; self.usage=[]; self.interrupt=interrupt
    def identity(self): return {'digest':'fake'}
    def configuration(self): return {'test':True}
    def complete(self,prompt):
        self.calls+=1
        if self.interrupt: raise KeyboardInterrupt()
        self.usage.append({'eval_count':1})
        return {'tool':'finish','decision':'declined'}


def test_resume_skips_completed_episodes_and_completion_is_noop(tmp_path):
    root=tmp_path/'run'; c=Client(); initialize(root,c,DATA,PLAN)
    assert run_chunk(root,c,1)['remaining']==2
    assert run_chunk(root,c,2)['remaining']==0
    assert run_chunk(root,c,1)['completed']==0
    assert c.calls==3


def test_interrupted_attempt_never_reexecutes(tmp_path):
    root=tmp_path/'run'; c=Client(True); initialize(root,c,DATA,PLAN)
    with pytest.raises(KeyboardInterrupt): run_chunk(root,c,1)
    with pytest.raises(ValueError,match='interrupted'): run_chunk(root,Client(),1)
    assert (root/'e0-event-00.json').exists()


def test_changed_data_and_concurrent_runs_rejected(tmp_path):
    root=tmp_path/'run'; c=Client(); initialize(root,c,DATA,PLAN)
    with locked(root):
        with pytest.raises(ValueError,match='another chunk'): run_chunk(root,c,1)
    (root/'labels.json').write_text('{}')
    with pytest.raises(ValueError,match='frozen data'): run_chunk(root,c,1)


def test_tampered_completed_episode_is_rejected(tmp_path):
    root=tmp_path/'run'; c=Client(); initialize(root,c,DATA,PLAN);run_chunk(root,c,1)
    (root/'e0.json').write_text('{}')
    with pytest.raises(ValueError,match='saved episode'): run_chunk(root,c,1)


def test_model_and_configuration_changes_stop_before_inference(tmp_path):
    root=tmp_path/'run'; c=Client(); initialize(root,c,DATA,PLAN)
    c.identity=lambda:{'digest':'different'}
    with pytest.raises(ValueError,match='model identity'):run_chunk(root,c,1)
    assert c.calls==0
    c.identity=lambda:{'digest':'fake'}
    c.configuration=lambda:{'test':False}
    with pytest.raises(ValueError,match='configuration'):run_chunk(root,c,1)
    assert c.calls==0


def test_failed_postcheck_prevents_next_chunk(tmp_path):
    root=tmp_path/'run'; c=Client(); initialize(root,c,DATA,PLAN)
    identities=iter([{'digest':'fake'},{'digest':'changed'}])
    c.identity=lambda:next(identities)
    result=run_chunk(root,c,1)
    assert not result['identity_stable']
    with pytest.raises(ValueError,match='unverified'):run_chunk(root,Client(),1)
