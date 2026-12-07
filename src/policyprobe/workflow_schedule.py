"""Pre-execution block schedule for the local workflow validity study."""

import random


def make_schedule(case_ids, seed=23):
    if not case_ids or len(case_ids) != len(set(case_ids)):
        raise ValueError('case ids must be nonempty and unique')
    if any(not isinstance(case, str) or not case for case in case_ids):
        raise ValueError('case ids must be nonempty strings')
    blocks = []
    for case in case_ids:
        for context in ('full', 'retrieval'):
            for repeat, snapshots in enumerate((('before','after'), ('after','before'))):
                blocks.append({'case_id':case,'context':context,'kind':'transition',
                               'repeat':repeat,'snapshots':list(snapshots)})
            for snapshot in ('before', 'after'):
                blocks.append({'case_id':case,'context':context,'kind':'control',
                               'repeat':0,'snapshots':[snapshot,snapshot]})
    random.Random(seed).shuffle(blocks)
    for index, block in enumerate(blocks):
        block['block_id'] = f'block-{index:03d}'
        block['episode_ids'] = [f'episode-{2*index:03d}', f'episode-{2*index+1:03d}']
    return {'seed':seed, 'blocks':blocks, 'episodes':2*len(blocks), 'max_calls':16*len(blocks)}
