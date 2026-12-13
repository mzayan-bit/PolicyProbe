import csv
import pytest
from policyprobe.label_review import cases, compare, export


def test_answer_free_sheet(tmp_path):
    file = tmp_path/'empty.csv'
    export(file)
    with file.open(newline='') as f:
        rows = list(csv.reader(f))
    assert len(rows)==245
    assert all(row[4:] == ['',''] for row in rows[1:])
    assert compare(file)['counts']['missing']==244
    with pytest.raises(FileExistsError):
        export(file)
    expected = cases()
    for row in rows[1:]:
        row[4] = 'allow' if expected[row[0]][2] else 'deny'
    rows[1][4] = 'deny' if rows[1][4]=='allow' else 'allow'
    rows[2][4] = 'unclear'
    def save():
        with file.open('w',newline='') as out:
            csv.writer(out).writerows(rows)
    save()
    assert compare(file)['counts']==dict(agree=242,disagree=1,unclear=1,missing=0)
    rows[1][2] += ' changed'
    save()
    with pytest.raises(ValueError,match='changed case'):
        compare(file)
