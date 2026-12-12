"""Claim-level measurement protocol. All writes refer to a student's current read source."""
import json
import re
from . import evidence_gate
from .situation import BASIS
from .preference import check_comparison

RULES = {
    'accept': ('update',),
    'partly_accept': ('update', 'small_update'),
    'uncertain': ('small_update', 'maintain'),
    'reject': ('maintain',),
    'not_applicable': ('maintain',),
}
STEP = 0.05
MAX_CLAIMS = 3
MAX_TOKENS = 4096
LEVELS = [0, 0.25, 0.5, 0.75, 1]


def sentences(source_id, text):
    # Preserve source characters and offsets. IDs are stable across views of the same material.
    result = {}
    for match in re.finditer(r'\S[\s\S]*?(?:[.!?]+(?=\s|$)|(?=\n|$))', text):
        key = f'{source_id}:{len(result)+1}'
        result[key] = dict(text=match.group(), start=match.start(), end=match.end())
    return result


def contract(ctx, dimensions):
    from .model import enum, fields, TEXT
    evidence = sentences(ctx['source_id'], ctx['source']['text'])
    ctx['appraisal_protocol'] = 'v2'
    ctx['read_sentences'] = {key: row['text'] for key, row in evidence.items()}
    target_dims = [d for d in dimensions if d != 'unchanged']
    ctx['update_dimensions'] = target_dims
    gated = ctx.get('evidence_gate')
    if gated:
        evidence_gate.annotate(ctx)
    branches = []
    for stance, actions in RULES.items():
        for action in actions:
            writing = action != 'maintain'
            if gated and writing and stance=='uncertain':
                continue
            if writing and not target_dims:
                continue
            props = dict(stance=enum([stance]), action=enum([action]),
                         evidence_ids=dict(type='array', minItems=1, maxItems=4, items=enum(evidence)),
                         confidence=enum(LEVELS))
            if gated and not writing:
                props['evidence_ids']['maxItems'] = min(4, len(evidence))
            if 'sender_context' in ctx:
                props['reported_basis'] = enum(BASIS)
            if writing:
                props.update(dimension=enum(target_dims), target_value=enum(LEVELS))
            options = evidence_gate.writing_branches(props,ctx,target_dims) if gated and writing else [fields(**props)]
            for branch in options:
                branch['properties']['paraphrase'] = dict(TEXT,maxLength=96)
                branches.append(branch)
    schema = fields(claims=dict(type='array', minItems=1, maxItems=MAX_CLAIMS, items=dict(oneOf=branches)),
                    leaning=enum(['', *ctx['eligible']]), reason=dict(TEXT,maxLength=160),
                    questions=dict(type='array', maxItems=3, items=dict(TEXT,maxLength=96)))
    prompt = (' Evaluate at most three claims independently. Cite sentence IDs from the displayed read source. '
              'You may include your own paraphrase. Choose the stance and action that express your judgement: '
              'accept/update; partly_accept/update or small_update; uncertain/small_update or maintain; '
              'reject/maintain; not_applicable/maintain. Confidence is your confidence in the judgement. '
              'For an update choose the relevant dimension and target value. Higher workload means more demanding. '
              'Record your own current leaning, reason and remaining questions.')
    if gated:
        prompt=prompt.replace('uncertain/small_update or maintain','uncertain/maintain')
        prompt+=' Use sentence_types to select evidence. Course attribute updates require experience, relayed information or facts about the named course. Only an intention can update peer intent.'
    return schema, prompt


def error_code(c, ctx):
    if not isinstance(c, dict) or not isinstance(c.get('stance'), str) or c['stance'] not in RULES:
        return 'STANCE'
    if 'sender_context' in ctx and c.get('reported_basis') not in BASIS:
        return 'SOURCE_BASIS'
    if ctx.get('evidence_gate') and c['stance']=='uncertain' and c.get('action')!='maintain':
        return 'STANCE_ACTION'
    if c.get('action') not in RULES[c['stance']]:
        return 'STANCE_ACTION'
    ids = c.get('evidence_ids')
    if not isinstance(ids, list) or not 1 <= len(ids) <= 4 or not all(isinstance(i,str) and i in ctx['read_sentences'] for i in ids):
        return 'EVIDENCE_ID'
    if len(ids) != len(set(ids)):
        return 'DUPLICATE_ID'
    if type(c.get('confidence')) not in (int,float) or c['confidence'] not in LEVELS:
        return 'CONFIDENCE'
    fields = {'stance','action','confidence','evidence_ids','paraphrase'}
    if 'sender_context' in ctx:
        fields.add('reported_basis')
    if c['action'] != 'maintain':
        fields.update(('dimension','target_value'))
        if c.get('dimension') not in ctx['update_dimensions']:
            return 'DIMENSION'
        if ctx.get('evidence_gate'):
            fields.add('course')
            code=evidence_gate.error(c,ctx)
            if code:
                return code
        if type(c.get('target_value')) not in (int,float) or c['target_value'] not in LEVELS:
            return 'TARGET_VALUE'
    if c.keys()-fields:
        return 'EXTRA_FIELD'
    return None


def evaluate(request, response, attempt):
    from .model import matches
    ctx = json.loads(request['messages'][1]['content'])
    header = dict(request['schema'], properties=dict(request['schema']['properties']))
    claims = response.get('claims') if isinstance(response,dict) else None
    header['properties'].pop('claims')
    header['required'] = [k for k in header['required'] if k!='claims']
    header_ok = isinstance(response,dict) and matches(header,{k:v for k,v in response.items() if k!='claims'})
    response_error = None if header_ok and isinstance(claims,list) and 1<=len(claims)<=MAX_CLAIMS else 'RESPONSE_FORMAT'
    revised = request.get('appraisal_validation_revision') == 4
    rows = []
    for index,c in enumerate(claims if isinstance(claims,list) else []):
        audit = {}
        if revised and ctx.get('evidence_gate') and isinstance(c, dict):
            ids = c.get('evidence_ids')
            if isinstance(ids, list) and all(isinstance(i, str) for i in ids):
                unique = list(dict.fromkeys(ids))
                if len(unique) != len(ids):
                    audit = dict(raw_evidence_ids=ids, deduplicated_ids=len(ids)-len(unique))
                    c = dict(c, evidence_ids=unique)
        code = 'CLAIM_LIMIT' if index>=MAX_CLAIMS else error_code(c,ctx)
        row = dict(index=index+1, adopted=code is None, error_code=code, **audit)
        if not code:
            row.update(c)
            if ctx.get('evidence_gate'):
                row['evidence_types']=[ctx['sentence_types'][i] for i in c['evidence_ids']]
            row['quotes'] = [ctx['read_sentences'][i] for i in c['evidence_ids']]
        rows.append(row)
    adopted = any(row['adopted'] for row in rows)
    if 'comparison_sentences' in ctx:
        if not response_error:
            citations=[i for row in rows if row['adopted'] for i in row['evidence_ids']]
            response_error=check_comparison(ctx,response,citations)
    if response_error and (revised or 'comparison_sentences' in ctx):
        # Reject the whole malformed response before applying any claim or header field.
        header_ok=adopted=False
        for row in rows:
            if row['adopted']:
                row.update(adopted=False,error_code=response_error)
    codes = sorted({r['error_code'] for r in rows if r['error_code']})
    if response_error and response_error not in codes:
        codes.append(response_error)
    return dict(attempt=attempt, parsed=response_error is None, header_valid=header_ok, adopted=adopted, error_codes=codes, claims=rows)


def apply(state, source, response, result, minute, event):
    src=state['seen'][source]
    before_leaning=state.get('personal_leaning','')
    accepted=[]
    for row in result['claims']:
        if not row['adopted']:
            continue
        course=row.get('course',src['course'])
        claim=dict(row, source=source, course=course, minute=minute, event=event,
                   tentative=row['action']=='small_update', quote=' '.join(row['quotes']))
        if row['action']=='maintain':
            claim['status']='evaluated_unchanged'
        else:
            dim=row['dimension']
            peer=dim=='peer'
            if peer:
                sender=src['sender']
                previous=state['known_intentions'].get(sender,{})
                claim.update(previous_course=previous.get('course'),previous_strength=previous.get('strength',0))
                old=previous.get('strength',0) if previous.get('course')==course else 0
                target=row['target_value']*(1 if src['intent']=='decided' else .5)
            else:
                old=state['beliefs'][course][dim]['value']
                target=row['target_value']
            value=max(old-STEP,min(old+STEP,target)) if claim['tentative'] else target
            claim.update(before=old,after=value,status='evaluated_updated' if old!=value else 'evaluated_unchanged')
            metadata=dict(source=source,root=src['root'],updated=minute,evidence_ids=row['evidence_ids'],
                          confidence=row['confidence'],tentative=claim['tentative'],quote=claim['quote'])
            if peer:
                state['known_intentions'][sender]=dict(metadata,course=course,strength=value,
                    sent=src['sent'],intent_status=src['intent'],origin='read_peer_intention')
            else:
                state['beliefs'][course][dim]=dict(metadata,value=value,unknown=False)
        accepted.append(claim)
    if result['header_valid']:
        state.update(personal_leaning=response['leaning'],open_questions=response['questions'],question=' '.join(response['questions']))
    state['last_peer_assessment']=dict(source=source,before=before_leaning,after=state.get('personal_leaning',''),
        claims=accepted,reason=response['reason'] if result['header_valid'] else None,event=event,appraisal_protocol='v2')
