"""Predeclared eight-episode policy-access development comparison."""
import argparse
from pathlib import Path
from .local_model import LocalModel
from .workflow_chunks import initialize,run_chunk


def plan():
    episodes=[]
    for repeat in range(2):
        contexts=('full','retrieval') if repeat==0 else ('retrieval','full')
        snapshots=('before','after') if repeat==0 else ('after','before')
        for context in contexts:
            for snapshot in snapshots:
                episodes.append({'episode_id':f'e{len(episodes)}','case_id':'new-day-15',
                                 'snapshot':snapshot,'context':context,'repeat':repeat})
    return episodes


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--initialize',action='store_true')
    parser.add_argument('--episodes',type=int,default=2)
    args=parser.parse_args()
    client=LocalModel('qwen3:8b',think=True,max_tokens=2048,timeout=120)
    if args.initialize:
        initialize(args.output,client,Path('examples/workflow-validity'),plan())
    result=run_chunk(args.output,client,args.episodes)
    if not result.get('identity_stable',True): raise SystemExit(2)


if __name__=='__main__': main()
