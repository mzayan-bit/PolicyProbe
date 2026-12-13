"""Reproduce December 13 development reports from a checkout, without inference."""
from pathlib import Path

from . import action_control_audit, cancellation, repeat_audit, reuse_cost, rule_grid
from .action_control_audit import require_equal


def verify():
    root = Path('results')
    cancellation.actions(root/'cancellation-study')
    reports = {
        'action-control-2026-12-13/summary.json': action_control_audit.audit,
        'action-repeats-2026-12-13/summary.json': repeat_audit.audit,
    }
    for filename, audit in reports.items():
        path = root/filename
        require_equal(cancellation.read(path), audit(path.parent), filename)
    require_equal(cancellation.read(root/'rule-grid-2026-12-13.json'),
                  rule_grid.audit(root/'cancellation-study'), 'grid')
    require_equal(cancellation.read(root/'reuse-cost-2026-12-13.json'),
                  reuse_cost.audit(), 'reuse costs')


if __name__ == '__main__':
    verify()
    print('Verified cancellation calls, action controls, repeats, rule grid and reuse costs.')
