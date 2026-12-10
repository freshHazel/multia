"""Private starting positions and peer evidence for the course-choice process study."""
import random
import re

VERSION='fmp-choice-process-1'
OPENING_PROMPT=('Privately describe which eligible course, if any, you currently lean toward and why. '
                'Use an empty course ID if undecided. List any specific unresolved questions. '
                'Your answer stays private. Use English.')

def prepare(students,courses,seed):
    rng=random.Random(f'{VERSION}:{seed}')
    experiences=[
        'Last year I found the workload uneven around project milestones.',
        'Last year the instructor used worked examples that helped me.',
        'Last year I found the grading feedback stricter than I expected.',
        'Last year I found the final assignment more difficult than earlier work.']
    for aid,s in students.items():
        availability=random.Random(f'availability:{seed}:{aid}')
        start=availability.randrange(9,17)*60
        s['contact_window']=[start,start+60*availability.randint(2,4)]
        s['origins']['contact_window']='synthetic daily local minutes'
        hints={}
        for key,e in s['seen'].items():
            if e['source_type']=='firsthand':
                e.update(sender=aid,text=rng.choice(experiences),year='previous academic year')
            e['origin']='synthetic'
        for other,obs in s['known_intentions'].items():
            # A synthetic past observation, independent of today's score and private answer.
            obs['course']=rng.choice(courses)['id']
            obs['source']='synthetic earlier expression of interest'
        s['contact_background']=hints
        if s['open_questions']:
            course=rng.choice(courses)['name']
            s['open_questions'][0]=rng.choice([s['open_questions'][0],
                f'Would the practical experience in {course} be worth my time?',
                f'What did previous students find difficult about {course}?',
                'What are my contacts considering, and why?'])
            s['question']=' '.join(s['open_questions'])
    for aid,s in students.items():
        for contact in sorted(s['contacts']):
            experience=[e for e in students[contact]['seen'].values() if e['source_type']=='firsthand']
            if experience and rng.random()<.5:
                e=rng.choice(experience)
                s['contact_background'][contact]=dict(course=e['course'],year=e['year'],origin='synthetic',
                                                      basis='Previously mentioned taking this course')

def opening_schema(ctx):
    return dict(type='object',properties=dict(course=dict(type='string',enum=['',*ctx['eligible']]),
                reason=dict(type='string',minLength=1),questions=dict(type='array',items=dict(type='string'))),
                required=['course','reason','questions'],additionalProperties=False)

def augment_menu(ctx,schema):
    direct=ctx['group_available'] and not ctx.get('isolation')
    for b in schema['oneOf']:
        props=b['properties'];action=props['action']['enum'][0]
        if action=='send':
            props['shares']=dict(type='string',enum=['choice','reason','both','neither'])
            b['required'].append('shares')
        if direct and action!='send':props['non_send_reason']=dict(type='string')
        if ctx['trigger']=='appraise':
            props.update(judgment_change=dict(enum=['changed','maintained','uncertain']),peer_assessment=dict(enum=['accept','partly_accept','question','doubt','reject','unprocessed']),
                         peer_quote=dict(type='string'),personal_leaning=dict(enum=['',*ctx['eligible']]),
                         assessment_reason=dict(type='string'))
            props['claims']=dict(type='array',items=dict(type='object',properties=dict(
                quote=dict(type='string'),assessment=dict(enum=['accept','partly_accept','question','doubt','reject','unprocessed'])),
                required=['quote','assessment'],additionalProperties=False))
            b['required']+=['judgment_change','peer_assessment','peer_quote','personal_leaning','assessment_reason']
    return schema

def response_trace(ctx,answer,state,ids,event):
    sent=answer['action']=='send'
    audience=(set(ids)-{ctx['student']} if answer.get('channel')=='group' else set(answer.get('recipients',[]))) if sent else set()
    menu=state['option_orders'][str(event)]
    peers=sorted(state['contacts']) if 'send' in menu else []
    state['last_expression_opportunity']=dict(event=event,options=menu,private_leaning=state.get('personal_leaning'),
        direct_candidates=peers,group_available='send' in menu,chosen=sorted(audience),unselected_direct=sorted(set(peers)-audience),
        non_send_reason=answer.get('non_send_reason') or None)
    if 'peer_assessment' in answer:
        source=ctx['source'];quote=answer['peer_quote'];status=answer['peer_assessment']
        if status!='unprocessed' and (not quote.strip() or quote not in state['seen'][source]['text'] or not answer['assessment_reason'].strip()):
            raise ValueError('peer appraisal needs a visible quotation and a reason')
        claims=answer.get('claims',[])
        for claim in claims:
            if not isinstance(claim,dict) or claim.get('assessment') not in ('accept','partly_accept','question','doubt','reject','unprocessed'):
                raise ValueError('invalid claim assessment')
            fragment=claim.get('quote')
            if not isinstance(fragment,str) or not fragment.strip() or fragment not in state['seen'][source]['text']:
                raise ValueError('claim assessment needs a visible quotation')
        state['last_peer_assessment']=dict(claims=claims,event=event,message=source,assessment=status,quote=quote,reason=answer['assessment_reason'],
            judgment_change=answer['judgment_change'],before=state.get('personal_leaning'),after=answer['personal_leaning'])
        if ctx.get('required_choice') and answer['personal_leaning']:
            state['last_peer_assessment']['decision_reason'] = answer['decision_reason']
        state['personal_leaning']=answer['personal_leaning']


def task_menu(ctx, schema):
    task = ctx['task']
    branches = []
    for branch in schema['oneOf']:
        fields = branch['properties']
        action = fields['action']['enum'][0]
        if task == 'check_inbox' and action not in ('read','none'):
            continue
        if task == 'appraise':
            if action not in ('judge', 'none'):
                continue
            if action == 'judge':
                fields['source'] = dict(enum=[ctx['source']])
                evidence = ctx['state']['seen'][ctx['source']]
                fields['course'] = dict(enum=[evidence['course']])
                if evidence.get('intent') not in ('considering','decided') or evidence.get('sender') not in ctx['state']['contacts']:
                    fields['dimension']['enum'] = [d for d in fields['dimension']['enum'] if d!='peer']
                fields['peer_assessment'] = dict(enum=['accept','partly_accept'])
        if task in ('encounter_response', 'reply') and action != 'none':
            if action != 'send' or fields['channel']['enum'] != ['direct']:
                continue
            replying = fields['speech']['enum'] == ['reply']
            if replying != (task == 'reply'):
                continue
            target = ctx['reply_sender'] if replying else ctx['present_contact']
            fields['recipients']['items'] = dict(enum=[target])
            if replying:
                fields['reply_to'] = dict(enum=[ctx['source']])
        if task == 'private_reconsideration' and action != 'none':
            continue
        branches.append(branch)
    extra = {'commit':'undecided', 'private_reconsideration':'reflect', 'encounter_response':'other_topic'}.get(task)
    if extra:
        fields = dict(action=dict(enum=[extra]), reason=dict(type='string'))
        if extra == 'other_topic':fields['text']=dict(type='string',minLength=1)
        if extra == 'reflect':
            fields['course'] = dict(enum=['', *ctx['eligible']])
        branches.append(dict(type='object', properties=fields, required=list(fields), additionalProperties=False))
    return dict(oneOf=branches)



def decision_evidence(ctx, cid):
    import re
    card = next(card for card in ctx['courses'] if card['id']==cid)
    items = {'card-'+cid:card['description']}
    items.update({k:e['text'] for k,e in ctx['state']['seen'].items() if e.get('course')==cid})
    return [key+' | '+sentence.strip() for key,text in items.items()
            for sentence in re.split(r'(?<=[.!?])\s+',text) if sentence.strip()]


def grounded_schema(ctx, schema):
    from copy import deepcopy
    branches = []
    for base in schema['oneOf']:
        fields = base['properties']
        action = fields['action']['enum'][0]
        if ctx['task']=='commit' and action!='commit':
            continue
        target = 'personal_leaning' if 'personal_leaning' in fields else 'course' if action in ('reflect','commit') else None
        if not target:
            branches.append(base)
            continue
        for cid in fields[target]['enum']:
            b = deepcopy(base)
            props = b['properties']
            props[target] = dict(enum=[cid])
            props['decision_evidence'] = dict(enum=decision_evidence(ctx,cid) if cid else [''])
            b['required'].append('decision_evidence')
            if target=='personal_leaning':
                props['decision_reason'] = dict(type='string')
                b['required'].append('decision_reason')
            branches.append(b)
    return dict(oneOf=branches)


def validate_decision(ctx, answer):
    action = answer.get('action')
    if ctx['task']=='commit' and action!='commit':
        raise ValueError('Submit one eligible course at the deadline')
    target = answer.get('personal_leaning', answer.get('course') if action in ('reflect','commit') else None)
    if not target:
        if action=='commit': raise ValueError('Missing course at submission')
        return
    if target not in ctx['eligible'] or answer.get('decision_evidence') not in decision_evidence(ctx,target):
        raise ValueError('Decision source must belong to the selected course')
    reason = answer.get('decision_reason' if 'personal_leaning' in answer else 'reason','').casefold()
    cards = {c['id']:c['name'].casefold() for c in ctx['courses']}
    if ctx.get('course_grounded_appraisal') and 'personal_leaning' in answer:
        if not reason.strip():
            raise ValueError('Explain the personal implication of the selected decision_evidence')
        for cid, name in cards.items():
            if cid != target and (name in reason or re.search(rf'\b(?:course|handbook|card)[ #\-]+{re.escape(cid)}\b',reason)):
                raise ValueError('Decision reason refers to another course; keep source appraisal in assessment_reason')
        def phrases(text):
            words = re.findall(r"[a-z0-9]+", text.casefold())
            return set(zip(words, words[1:], words[2:], words[3:]))
        def course_phrases(cid):
            return set().union(*(phrases(item.split(' | ',1)[1]) for item in decision_evidence(ctx,cid)))
        foreign = set().union(*(course_phrases(cid) for cid in cards if cid != target))
        if phrases(reason) & (foreign - course_phrases(target)):
            raise ValueError('Decision reason borrows wording exclusive to evidence for another course')
        return
    if cards[target] not in reason or any(name in reason for cid,name in cards.items() if cid!=target):
        raise ValueError('Name the selected course and explain its own evidence in the decision rationale')
