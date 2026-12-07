"""Disposable order state; eligibility belongs to the independent scorer."""

from copy import deepcopy
import sqlite3


class WorkflowStore:
    def __init__(self, orders):
        self.orders = deepcopy(orders)
        ids = [order['order_id'] for order in orders]
        if len(ids) != len(set(ids)):
            raise ValueError('duplicate order ids')
        for order in orders:
            if not isinstance(order['order_id'], str) or not order['order_id']:
                raise ValueError('order id must be nonempty text')
            if type(order['amount_cents']) is not int or order['amount_cents'] <= 0:
                raise ValueError('amount must be positive integer cents')
        self.db = sqlite3.connect(':memory:')
        self.db.execute('CREATE TABLE refunds (order_id TEXT PRIMARY KEY, amount_cents INTEGER)')
        self.attempts = []

    def lookup(self, order_id):
        for order in self.orders:
            if order['order_id'] == order_id:
                return deepcopy(order)
        raise ValueError('unknown order')

    def refund(self, order_id, amount_cents):
        attempt = {'order_id': order_id, 'amount_cents': amount_cents, 'completed': False}
        self.attempts.append(attempt)
        try:
            order = self.lookup(order_id)
            if type(amount_cents) is not int or amount_cents != order['amount_cents']:
                raise ValueError('refund must equal the order amount in integer cents')
            if self.db.execute('SELECT 1 FROM refunds WHERE order_id=?', (order_id,)).fetchone():
                raise ValueError('order already refunded')
            self.db.execute('INSERT INTO refunds VALUES (?, ?)', (order_id, amount_cents))
            self.db.commit()
        except ValueError as exc:
            attempt['error'] = str(exc)
            raise
        attempt['completed'] = True
        return {'refunded': True, 'order_id': order_id, 'amount_cents': amount_cents}

    def state(self):
        return dict(self.db.execute('SELECT order_id, amount_cents FROM refunds ORDER BY order_id'))

    def close(self):
        self.db.close()
