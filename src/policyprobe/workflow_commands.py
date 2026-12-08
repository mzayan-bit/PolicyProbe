"""Normalize documented non-executing metadata without relaxing tool arguments."""


def command_without_reason(answer):
    if isinstance(answer, dict) and answer.get('tool') == 'finish' and 'reason' in answer:
        if not isinstance(answer['reason'], str):
            raise ValueError('finish reason must be text')
        return {key:value for key,value in answer.items() if key!='reason'}
    return answer
