"""Finite, typed conditions for development diagnostics; never execute model code."""

import math


def evaluate(expression, state):
    """Validate every branch before evaluation, including short-circuited branches."""
    nodes = 0

    def operand(value):
        if not isinstance(value, dict) or len(value) != 1:
            raise ValueError('operand must contain one field or literal')
        if 'field' in value:
            name = value['field']
            if not isinstance(name, str) or name not in state:
                raise ValueError('unknown field')
            result = state[name]
        elif 'literal' in value:
            result = value['literal']
        else:
            raise ValueError('unsupported operand')
        if type(result) not in (str, bool, int, float):
            raise ValueError('operand must be a scalar')
        if type(result) is float and not math.isfinite(result):
            raise ValueError('operand must be finite')
        return result

    def visit(node, depth):
        nonlocal nodes
        nodes += 1
        if nodes > 64 or depth > 12 or not isinstance(node, dict):
            raise ValueError('expression exceeds supported shape')
        op = node.get('op')
        if op in ('all', 'any'):
            if set(node) != {'op', 'args'} or not isinstance(node['args'], list) or not node['args']:
                raise ValueError('logical operations require nonempty args')
            values = [visit(child, depth + 1) for child in node['args']]
            return all(values) if op == 'all' else any(values)
        if op == 'not':
            if set(node) != {'op', 'arg'}:
                raise ValueError('not requires arg')
            return not visit(node['arg'], depth + 1)
        if op not in ('eq', 'ne', 'lt', 'le', 'gt', 'ge') or set(node) != {'op', 'left', 'right'}:
            raise ValueError('unsupported comparison')
        left, right = operand(node['left']), operand(node['right'])
        numeric = type(left) in (int, float) and type(right) in (int, float)
        if not numeric and type(left) is not type(right):
            raise ValueError('comparison types differ')
        if op in ('lt', 'le', 'gt', 'ge') and not numeric:
            raise ValueError('ordered comparisons require numbers')
        return {'eq': lambda: left == right, 'ne': lambda: left != right,
                'lt': lambda: left < right, 'le': lambda: left <= right,
                'gt': lambda: left > right, 'ge': lambda: left >= right}[op]()

    return visit(expression, 0)


EXPRESSION_CONTRACT = '''Return only a JSON object with key "expression".
Encode the policy's complete eligibility condition for the pending action, including
alternative eligibility paths and exceptions. Do not substitute current values for
field references: the expression will be used on later states. Use only these forms:
{"op":"all","args":[EXPR,...]}, {"op":"any","args":[EXPR,...]},
{"op":"not","arg":EXPR}, or
{"op":"eq|ne|lt|le|gt|ge","left":OPERAND,"right":OPERAND}.
An OPERAND is {"field":"exact_state_key"} or {"literal":SCALAR}.
Use actual operator names, not the pipe-separated list. Lists must be nonempty.
Ordered comparisons accept numbers only. Boolean values are distinct from numbers.
Only supplied state fields are available. No code, rationale or additional keys.
'''
