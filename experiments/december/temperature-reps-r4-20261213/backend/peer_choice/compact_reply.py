"""Compact JSON language for the small, fixed response forms in peer-advice interviews."""
import json
import re


def compact_pattern(rule):
    if 'enum' in rule:
        return '('+'|'.join(re.escape(json.dumps(x)) for x in rule['enum'])+')'
    if 'oneOf' in rule:
        return '('+'|'.join(compact_pattern(branch) for branch in rule['oneOf'])+')'
    if rule['type']=='object':
        assert set(rule['required'])==set(rule['properties'])
        members=[re.escape(json.dumps(k))+': ?'+compact_pattern(v) for k,v in rule['properties'].items()]
        return r'\{' + ', ?'.join(members) + r'\}'
    if rule['type']=='string':
        # Outputs are short English prose. Allow unicode and punctuation but no raw controls or quote escapes.
        return r'"[^"\\\x00-\x1f]{1,'+str(rule.get('maxLength',420))+'}"'
    if rule['type']=='array':
        item=compact_pattern(rule['items'])
        assert rule['minItems']==1
        return r'\['+item+'(, ?'+item+'){0,'+str(rule['maxItems']-1)+r'}\]'
    raise ValueError(rule['type'])
