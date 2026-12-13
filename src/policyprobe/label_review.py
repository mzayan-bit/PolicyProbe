"""Create an answer-free reviewer CSV or compare a returned sheet locally."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path

from . import masking, replication

HEADERS = ['id','action','policy','facts','decision','note']


def cases():
    items = {}
    for source, checks in ((replication, replication.ORACLE), (masking, masking.CHECKS)):
        for name, w in source.fixtures():
            states = w['examples']+w['grid'] if source is replication else w['near']+w['far']
            for facts in states:
                text = json.dumps(facts, sort_keys=True)
                key = 'p'+sha256((name+' '+text).encode()).hexdigest()[:14]
                if key in items:
                    raise ValueError('duplicate case')
                items[key] = ([key,w['action'],w['policy'],text],name,checks[name](*facts.values()))
    return items


def export(path):
    items = cases()
    with path.open('x',newline='',encoding='utf-8') as out:
        writer = csv.writer(out)
        writer.writerow(HEADERS)
        for key in sorted(items):
            writer.writerow(items[key][0]+['',''])


def compare(path):
    remaining = cases()
    counts = {'agree':0,'disagree':0,'unclear':0,'missing':0}
    flagged = []
    with path.open(newline='',encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        if next(reader,[]) != HEADERS:
            raise ValueError('unexpected header')
        for row in reader:
            if len(row)!=6 or row[0] not in remaining:
                raise ValueError('invalid or duplicate case')
            fields, name, expected = remaining.pop(row[0])
            if row[:4] != fields:
                raise ValueError('changed case '+row[0])
            decision = row[4].strip().lower()
            if decision not in ('','allow','deny','unclear'):
                raise ValueError('unexpected decision '+row[0])
            if decision in ('allow','deny'):
                status = 'agree' if (decision=='allow') is expected else 'disagree'
            else:
                status = decision or 'missing'
            counts[status] += 1
            if status!='agree':
                flagged.append(dict(id=row[0],case=name,status=status,note=row[5]))
    if remaining:
        raise ValueError('missing case rows')
    return dict(counts=counts,flagged=flagged)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode',choices=['export','compare'])
    parser.add_argument('path',type=Path)
    args = parser.parse_args()
    if args.mode=='export':
        export(args.path)
    else:
        print(json.dumps(compare(args.path),indent=2))
