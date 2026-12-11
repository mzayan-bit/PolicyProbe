"""Read-only inventory of a pinned TDAD artifact; never imports its code."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from .output import write_report


def inventory(root):
    root=Path(root)
    runs=[]
    hashes={}
    for path in sorted((root/'results').glob('*.json')):
        hashes[str(path.relative_to(root))]=sha256(path.read_bytes()).hexdigest()
        value=json.loads(path.read_text())
        # all_runs and aggregated are duplicate/derived views, not new experiments.
        if isinstance(value,dict) and all(k in value for k in ('run_id','spec','version','metrics')):
            runs.append(value)
    ids=[(r['spec'],r['run_id']) for r in runs]
    if len(ids)!=len(set(ids)):
        raise ValueError('duplicate individual run records')
    all_path=root/'results'/'all_runs.json'
    combined=json.loads(all_path.read_text()) if all_path.exists() else None
    combined_ids=[(r['spec'],r['run_id']) for r in combined] if isinstance(combined,list) else None
    aggregate_path=root/'results'/'aggregated.json'
    aggregate=json.loads(aggregate_path.read_text()) if aggregate_path.exists() else {}
    groups=Counter(f"{r['spec']}/{r['version']}" for r in runs)
    bodies={visibility:sorted(str(p.relative_to(root)) for p in (root/visibility).rglob('test_*.py'))
            for visibility in ('tests_visible','tests_hidden')}
    specs=sorted(str(p.relative_to(root)) for p in (root/'specs/core').glob('*/v*/spec.yaml'))
    for name in specs+['LICENSE','pyproject.toml','tdadlib/runtime/runner.py']:
        path=root/name
        if path.is_file():hashes[name]=sha256(path.read_bytes()).hexdigest()
    return {'individual_run_count':len(runs),'runs_by_spec_version':dict(sorted(groups.items())),
            'combined_run_count':len(combined) if isinstance(combined,list) else None,
            'combined_ids_match':Counter(combined_ids)==Counter(ids) if combined_ids is not None else None,
            'aggregate_groups':sorted(aggregate) if isinstance(aggregate,dict) else None,
            'aggregate_groups_missing_from_current_runs':sorted(set(groups)-set(aggregate)) if isinstance(aggregate,dict) else None,
            'spec_files':specs,'generated_test_bodies':bodies,
            'jsonl_files':sorted(str(p.relative_to(root)) for p in root.rglob('*.jsonl')),
            'individual_record_fields':sorted(set().union(*(set(r) for r in runs))) if runs else [],
            'file_hashes':hashes,
            'limitations':'Structural inventory only. Missing test_*.py or JSONL files does not prove absence of every possible trace format. Aggregate pass counts cannot identify which cases changed outcome.'}


def transition_bounds(total,old_passed,new_passed):
    """Sharp bounds assuming exactly the same binary-scored case set, once each."""
    if any(type(x) is not int for x in (total,old_passed,new_passed)) or not 0<=old_passed<=total or not 0<=new_passed<=total:
        raise ValueError('valid integer counts on the same case set are required')
    return {'introduced_failure_min':max(0,old_passed-new_passed),
            'introduced_failure_max':min(old_passed,total-new_passed)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('checkout',type=Path)
    p.add_argument('--expected-revision',required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    revision=subprocess.run(['git','-C',str(a.checkout),'rev-parse','HEAD'],check=True,capture_output=True,text=True).stdout.strip()
    if revision!=a.expected_revision: p.error('checkout revision differs from declared pin')
    result=inventory(a.checkout)
    result.update(repository='https://github.com/f-labs-io/tdad-paper-code',revision=revision,
                  scope='external artifact availability audit; no reproduction or new inference')
    write_report(a.output,result)


if __name__=='__main__':main()
