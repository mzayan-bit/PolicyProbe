"""Predeclared analysis of complete Boolean decision tables."""
from statistics import mean


def contrast(rows, match_length=False):
    groups = {}
    for r in rows:
        key = (r['case'],r['model'],r['reverse'],r['label'])
        length = min(m.bit_count() for m in r['reasons']) if match_length else 0
        buckets = groups.setdefault(key,{}).setdefault(length, [[],[]])
        buckets[int(len(r['reasons'])>1)].append(r['answer'] is r['label'])
    scores = []
    for lengths in groups.values():
        matched = [b for b in lengths.values() if all(b)]
        if matched:
            scores.append([mean(mean(b[i]) for b in matched) for i in (0,1)])
    if len(scores) != len(groups):
        raise ValueError('unmatched policy or label')
    a,b = [mean(s[i] for s in scores) for i in (0,1)]
    return dict(groups=len(groups),single=a,multiple=b,gap=b-a)


def summary(rows):
    valid = [r for r in rows if r['answer'] is not None]
    return dict(n=len(rows),correct=sum(r['answer'] is r['label'] for r in rows),
                wrong_allow=sum(r['answer'] and not r['label'] for r in valid),
                wrong_stop=sum(not r['answer'] and r['label'] for r in valid),
                unknown=len(rows)-len(valid), primary=contrast(rows), matched=contrast(rows,True))


def analyze(rows):
    cases = sorted({r['case'] for r in rows})
    models = sorted({r['model'] for r in rows})
    paired, tables = {}, {}
    for r in rows:
        paired.setdefault((r['case'],r['model'],r['state']),[]).append(r['answer'])
        tables.setdefault((r['case'],r['model'],r['reverse']),[]).append(r)
    if any(len(v)!=2 for v in paired.values()) or any(len(v)!=16 for v in tables.values()):
        raise ValueError('incomplete pairs')
    pairs = [v for v in paired.values() if None not in v]
    shortcuts = {}
    for c in cases:
        group = [r for r in rows if r['case']==c]
        gaps = [contrast([dict(r,answer=(bool(r['state'] & bit) ^ negate)) for r in group])['gap']
                for bit in (1,2,4,8) for negate in (True,False)]
        shortcuts[c] = [min(gaps),max(gaps)]
    return dict(overall=summary(rows), valid_pairs=len(pairs), flips=sum(a!=b for a,b in pairs),
                tables=len(tables),constant=sum(len({r['answer'] for r in v})==1 and
                    v[0]['answer'] is not None for v in tables.values()),
                perfect=sum(all(r['answer'] is r['label'] for r in v) for v in tables.values()),
                by_case={k:summary([r for r in rows if r['case']==k]) for k in cases},
                by_model={k:summary([r for r in rows if r['model']==k]) for k in models},
                by_order={k:summary([r for r in rows if r['reverse']==v])
                          for k,v in [('forward',False),('reverse',True)]},
                omitted={k:contrast([r for r in rows if r['case']!=k]) for k in cases},
                constant_baseline=contrast([dict(r,answer=False) for r in rows]),
                shortcut_gap_range=shortcuts)
