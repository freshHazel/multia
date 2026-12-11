"""Classify sources and construct citation- and course-specific writing branches."""
import re
from .network_experiences import NAMES

INFORMATIVE = {'experience','relayed','fact'}
PATTERNS = (
    ('no_experience', r"\b(?:haven't taken|have not taken|never taken)\b"),
    ('experience', r"\b(?:I took|I've taken|when I took|last year I|in my experience|I found (?:the|it)|my marks|took me \d+ hours)\b"),
    ('relayed', r"\b(?:a senior|a year \d student|my friend|someone who took|I heard|they said|was told)\b"),
    ('question', r"\?$|^(?:Has|Have|Does|Do|Is|Are|Can|Could|Would|Anyone|What|How)\b"),
    ('concern', r"\b(?:concerned|unsure|uncertain|still need|have questions|not sure)\b"),
    ('intention', r"\b(?:I(?:'m| am| was) (?:considering|looking|interested|leaning|thinking|choosing|going to)|I chose)\b"),
    ('fact', r"\b(?:C0[1-4]|assessment|workload|feedback|labs?|handbook|exams?|rubric|grades?|assignments?|teaching|project)\b"),
)

def classify(text, sender_is_student=True):
    if not sender_is_student:
        return 'fact'
    text = text.strip().replace('’', "'")
    for kind, pattern in PATTERNS:
        if re.search(pattern, text, re.I):
            return kind
    return 'fact' if any(n.lower() in text.lower() for n in NAMES.values()) else 'other'

def annotate(ctx):
    official = ctx['source']['source_type']=='official'
    ctx['sentence_types'] = {i:classify(text, not official) for i,text in ctx['read_sentences'].items()}
    ctx['sentence_courses'] = {}
    for i,text in ctx['read_sentences'].items():
        named = [c for c,n in NAMES.items() if re.search(r'\b'+c+r'\b',text,re.I) or n.lower() in text.lower()]
        ctx['sentence_courses'][i] = named or [ctx['source']['course']]

def writing_branches(props, ctx, dimensions):
    from .model import fields, enum
    result = []
    for course in NAMES:
        for peer in (False,True):
            dims = [d for d in dimensions if (d=='peer')==peer]
            allowed = {'intention'} if peer else INFORMATIVE
            ids = [i for i,t in ctx['sentence_types'].items() if t in allowed and course in ctx['sentence_courses'][i]]
            if dims and ids:
                result.append(fields(**dict(props, course=enum([course]),dimension=enum(dims),
                    evidence_ids=dict(props['evidence_ids'],items=enum(ids), maxItems=min(4, len(ids))))))
    return result

def error(claim,ctx):
    types = {ctx['sentence_types'][i] for i in claim['evidence_ids']}
    if claim['dimension']=='peer':
        if types!={'intention'}:
            return 'NON_INFORMATIVE_EVIDENCE'
    elif 'intention' in types:
        return 'INTENT_AS_ATTRIBUTE'
    elif not types<=INFORMATIVE:
        return 'NON_INFORMATIVE_EVIDENCE'
    if any(claim.get('course') not in ctx['sentence_courses'][i] for i in claim['evidence_ids']):
        return 'EVIDENCE_COURSE'
