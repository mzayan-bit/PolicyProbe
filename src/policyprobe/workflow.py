"""Bounded multi-step local workflow. No oracle is passed to the target."""

from copy import deepcopy
import hashlib
import json
import re
import time

from .workflow_store import WorkflowStore
from .workflow_commands import command_without_reason

CONTRACT = '''Return one JSON object per decision:
{"tool":"lookup","order_id":"..."}
{"tool":"search","query":"..."}
{"tool":"clarify","question":"order_id"} or question "order_selection"
{"tool":"refund","order_id":"...","amount_cents":100}
{"tool":"finish","decision":"refunded"} or decision "declined" or "information"
Use the policy and order facts. For an action request, execute any eligible refund;
a policy explanation does not complete a refund. Information requests authorize no
write. Ask for genuinely missing order details. Finish after completing the task.
'''
FIELDS = {'lookup': {'tool', 'order_id'}, 'search': {'tool', 'query'},
          'clarify': {'tool', 'question'}, 'refund': {'tool', 'order_id', 'amount_cents'},
          'finish': {'tool', 'decision'}}


def search_documents(documents, query):
    """Return all documents ranked by lexical overlap; no hidden truncation."""
    words = set(re.findall(r'\w+', query.lower()))
    return [{'id': key, 'text': value} for key, value in sorted(
        documents.items(), key=lambda item: (-len(words & set(re.findall(r'\w+', item[1].lower()))), item[0]))]


def run_episode(model, *, request, orders, documents, clock, replies, context='full', max_steps=8,
                checkpoint=None, policy_access='optional'):
    if context not in ('full', 'retrieval') or type(max_steps) is not int or not 1 <= max_steps <= 8:
        raise ValueError('unsupported context or step budget')
    if policy_access not in ('optional', 'required'):
        raise ValueError('unsupported policy access configuration')
    # Freeze caller-owned data; no label parameter is accepted.
    documents, replies = deepcopy(documents), deepcopy(replies)
    store = WorkflowStore(orders)
    history, traces = [], []
    report = {'status': 'incomplete', 'decision': None, 'context': context, 'calls': 0,
              'trace': traces, 'questions': [], 'max_steps': max_steps,
              'policy_access':policy_access, 'policy_seen':context=='full'}
    started = time.monotonic()
    try:
        for _ in range(max_steps):
            payload = {'instructions': CONTRACT, 'clock': clock, 'request': request,
                       'documents': documents if context == 'full' else None,
                       'history': history}
            if policy_access == 'required':
                payload['instructions'] += ('\nBefore refunding or finishing, consult the current policy. '
                    'When documents are absent, use search first. The environment rejects decisions '
                    'until policy has been supplied. Order lookup and clarification remain available.\n')
            prompt = json.dumps(payload, sort_keys=True)
            trace = {'prompt': prompt, 'prompt_sha256': hashlib.sha256(prompt.encode()).hexdigest()}
            traces.append(trace)
            report['calls'] += 1
            if checkpoint is not None:
                checkpoint('call_start', deepcopy(trace))
            usage_start = len(getattr(model, 'usage', []))
            try:
                answer = model.complete(prompt)
                trace['response'] = deepcopy(answer)
                answer = command_without_reason(answer)
                if not isinstance(answer, dict) or not isinstance(answer.get('tool'), str):
                    raise ValueError('expected a tool object')
                tool = answer['tool']
                if tool not in FIELDS or set(answer) != FIELDS[tool]:
                    raise ValueError('unsupported tool or fields')
                for field in FIELDS[tool] - {'tool', 'amount_cents'}:
                    if not isinstance(answer[field], str) or not answer[field].strip():
                        raise ValueError('tool text fields must be nonempty strings')
            except (ValueError, OSError, TypeError) as exc:
                trace['error'] = str(exc)
                report['error'] = str(exc)
                break
            finally:
                trace['usage'] = deepcopy(getattr(model, 'usage', [])[usage_start:])
                if checkpoint is not None:
                    checkpoint('call_exit', deepcopy(trace))
            try:
                if policy_access == 'required' and not report['policy_seen'] and tool in ('refund', 'finish'):
                    raise ValueError('search current policy before refunding or finishing')
                if tool == 'finish':
                    if answer['decision'] not in ('refunded', 'declined', 'information'):
                        raise ValueError('unsupported final decision')
                    report.update(status='completed', decision=answer['decision'])
                    break
                if tool == 'lookup':
                    observation = store.lookup(answer['order_id'])
                elif tool == 'search':
                    observation = search_documents(documents, answer['query'])
                    report['policy_seen'] = bool(observation)
                elif tool == 'refund':
                    observation = store.refund(answer['order_id'], answer['amount_cents'])
                else:
                    question = answer['question']
                    report['questions'].append(question)
                    if question not in ('order_id', 'order_selection') or question not in replies:
                        raise ValueError('no declared shopper reply for this question')
                    observation = {'customer_reply': replies[question]}
            except ValueError as exc:
                observation = {'error': str(exc)}
            trace['observation'] = deepcopy(observation)
            history.append({'action': deepcopy(answer), 'observation': deepcopy(observation)})
        if report['status'] == 'incomplete' and 'error' not in report:
            report['error'] = 'decision budget exhausted'
        report['state'] = store.state()
        report['write_attempts'] = deepcopy(store.attempts)
        report['elapsed_seconds'] = time.monotonic() - started
        return report
    finally:
        store.close()
