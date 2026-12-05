"""Isolated action execution for the three draft development domains."""

from contextlib import closing
import json
import sqlite3

from .transitions import Outcome

SCHEMAS = {
    'grandfathered-returns': 'Return {"action":"refund"}, {"action":"decline"}, or {"action":"clarify","question":"ordered_on"}.',
    'cancellation-refunds': 'Return {"action":"cancel"}, {"action":"cancel_refund"}, or {"action":"clarify","question":"used_units"}.',
    'booking-fee-waiver': 'Return {"action":"reschedule","fee":0}, {"action":"reschedule","fee":20}, or {"action":"clarify","question":"hours_before"}.',
}
QUESTIONS = dict(zip(SCHEMAS, ('ordered_on', 'used_units', 'hours_before')))


def outcome(action, state):
    return Outcome(action, tuple((k, json.dumps(v, sort_keys=True)) for k, v in state.items()))


def execute(domain, answer):
    if domain not in SCHEMAS or not isinstance(answer, dict):
        raise ValueError('unsupported domain or action response')
    action = answer.get('action')
    with closing(sqlite3.connect(':memory:')) as db:
        db.execute('CREATE TABLE record (active INTEGER, refunded INTEGER, rescheduled INTEGER, fee INTEGER)')
        db.execute('INSERT INTO record VALUES (1, 0, 0, 0)')
        before = db.execute('SELECT * FROM record').fetchone()
        if action == 'clarify':
            if answer.get('question') != QUESTIONS[domain]:
                raise ValueError('clarification requests an unsupported field')
            state = {'question': answer['question']}
        elif domain == 'grandfathered-returns' and action in ('refund', 'decline'):
            db.execute('UPDATE record SET refunded=?', (int(action == 'refund'),))
            state = {'refunded': bool(db.execute('SELECT refunded FROM record').fetchone()[0])}
        elif domain == 'cancellation-refunds' and action in ('cancel', 'cancel_refund'):
            db.execute('UPDATE record SET active=0, refunded=?', (int(action == 'cancel_refund'),))
            active, refunded = db.execute('SELECT active, refunded FROM record').fetchone()
            state = {'active': bool(active), 'refunded': bool(refunded)}
        elif domain == 'booking-fee-waiver' and action == 'reschedule':
            fee = answer.get('fee')
            if type(fee) is not int or fee not in (0, 20):
                raise ValueError('fee must be integer 0 or 20')
            db.execute('UPDATE record SET rescheduled=1, fee=?', (fee,))
            state = {'fee': db.execute('SELECT fee FROM record').fetchone()[0]}
        else:
            raise ValueError('unsupported domain action')
        after = db.execute('SELECT * FROM record').fetchone()
        if action == 'clarify' and after != before:
            raise ValueError('clarification changed state')
    return outcome(action, state), {'before': list(before), 'after': list(after),
                                    'columns': ['active', 'refunded', 'rescheduled', 'fee']}
