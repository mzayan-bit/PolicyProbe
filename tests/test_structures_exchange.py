import csv
import json

import pytest

from policyprobe.structures_exchange import export, prompts, score


def write(path, rows):
    with path.open('w', newline='', encoding='utf-8') as stream:
        csv.writer(stream).writerows(rows)


def test_blind_export_and_pair_replay(tmp_path):
    path = tmp_path/'blind.csv'
    export(path)
    other = tmp_path/'second.csv'
    export(other)
    assert path.read_bytes() == other.read_bytes()
    with pytest.raises(FileExistsError):
        export(path)
    with path.open(newline='', encoding='utf-8') as stream:
        header, *rows = csv.reader(stream)
    assert header == ['id', 'prompt', 'answer']
    assert len(rows) == len({r[0] for r in rows}) == 192
    truth = prompts()
    grouped = {}
    for row in rows:
        key, prompt, answer = row
        assert not answer
        data = json.loads(prompt)
        assert set(data) == {'action', 'policy', 'facts', 'instructions'}
        item = truth[key]
        grouped.setdefault((item['case'], item['state']), []).append(list(data['facts'].items()))
        row[2] = 'allow' if item['label'] else 'deny'
    assert len(grouped) == 96
    assert all(first == second[::-1] for first, second in grouped.values())
    write(path, [header, *reversed(rows)])
    result = score(path, 'test')
    assert result['by_model']['test']['correct'] == 192
    assert result['perfect'] == 12 and result['flips'] == 0
    rows[0][2] = 'unknown'
    rows[1][2] = 'deny' if rows[1][2] == 'allow' else 'allow'
    write(path, [header, *rows])
    result = score(path)
    assert result['valid_pairs'] == 95 and result['flips'] == 1
    assert result['overall']['unknown'] == 1
    assert result['overall']['correct'] == 190


@pytest.mark.parametrize('issue', ['duplicate', 'missing', 'changed', 'blank', 'typo'])
def test_invalid_submission(tmp_path, issue):
    path = tmp_path/'predictions.csv'
    rows = [[key, item['prompt'], 'deny'] for key, item in prompts().items()]
    if issue == 'duplicate':
        rows[1] = rows[0]
    elif issue == 'missing':
        rows.pop()
    elif issue == 'changed':
        rows[0][1] += ' '
    else:
        rows[0][2] = '' if issue == 'blank' else 'alow'
    write(path, [['id', 'prompt', 'answer'], *rows])
    with pytest.raises(ValueError):
        score(path)
