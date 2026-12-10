"""The action contract is restricted to options visible to the acting student."""
import hashlib
import json
import os
import time
import httpx

from . import interface, peer
from .request_audit import ObserverLeak, check_request

def action_schema(ctx):
    if ctx.get('snapshot_judgement'):
        return dict(type='object',properties=dict(order=dict(type='array',items=dict(enum=ctx['eligible']),minItems=len(ctx['eligible']),maxItems=len(ctx['eligible'])),reason=dict(type='string')),required=['order','reason'],additionalProperties=False)
    if ctx.get("private_opening"):
        schema=peer.opening_schema(ctx)
        if ctx.get('record_tradeoff'):
            schema['properties'].update(alternative=dict(enum=ctx['eligible']),tradeoff=dict(type='string',minLength=1))
            schema['required']+=['alternative','tradeoff']
        return schema
    old=base_schema(ctx)
    result=interface.schema(ctx,old) if ctx.get('interface_v3') else old
    if not ctx.get('peer_protocol'):
        return result
    menu = peer.task_menu(ctx, peer.augment_menu(ctx,result))
    return peer.grounded_schema(ctx, menu) if ctx.get("required_choice") else menu

def base_schema(ctx):
    if ctx.get('natural') and ctx['trigger']=='deadline_final':
        return {'oneOf':[dict(type='object',properties=dict(action=dict(enum=[action]),reason=dict(type='string'),
            **({'course':dict(enum=(ctx['eligible'] if ctx.get('peer_protocol') else [r['course'] for r in ctx['ranking'] if not r['excluded']]))} if action=='commit' else {})),
            required=['action','reason']+(['course'] if action=='commit' else []),additionalProperties=False)
            for action in ('commit','defer','reserve')]}
    if ctx.get('discussion_turn'):
        course_ids=(ctx['eligible'] if ctx.get('peer_protocol') else [r['course'] for r in ctx['ranking'] if not r['excluded']])
        schema=dict(type='object',properties=dict(action=dict(type='string',enum=['position']),
                    course=dict(type='string',enum=course_ids),text=dict(type='string',minLength=1)),
                    required=['action','course','text'],additionalProperties=False)
        if ctx.get('source'):
            schema['properties']['peer_quote']=dict(type='string',minLength=1)
            schema['required'].append('peer_quote')
        return schema
    courses=[c['id'] for c in ctx['courses']] if ctx.get('peer_protocol') else [r['course'] for r in ctx['ranking']]
    def enum(values):return dict(type='string',enum=values)
    actions=['wait','plan','commit']
    if not ctx.get('isolation') and (ctx.get('group_available',True) or ctx.get('reply_sender')):actions.append('send')
    if ctx['state']['inbox']:actions.append('read')
    if ctx['handbooks_available']:actions.append('consult')
    if ctx['state']['seen']:actions.append('judge')
    props=dict(action=enum(actions),reason=dict(type='string'),concern=dict(type='string'),course=enum(courses),
               delay=dict(type='integer',minimum=1),channel=enum(['direct','multicast','group']),
               recipients=dict(type='array',items=enum(list(dict.fromkeys([*ctx['state']['contacts'], *([ctx['reply_sender']] if ctx.get('reply_sender') else [])])))),text=dict(type='string'),
               speech=enum(['question','statement','reply']),outcome=enum(['answered','unknown','declined','deferred']),
               confidence=dict(type='number',minimum=0,maximum=1),intent=enum(['','considering','decided']),source=enum(['',*ctx['state']['seen']]),
               reply_to=enum(['',*ctx['state']['seen']]),quote=dict(type='string'),value=dict(type='number',minimum=0,maximum=1),
               dimension=enum(['interest','career','teaching','workload','grade','assessment','team','peer']))
    if ctx['state']['inbox']:props['message']=dict(type='integer',enum=ctx['state']['inbox'])
    required={'wait':[], 'plan':['delay'], 'read':['message'], 'consult':['course'], 'commit':['course'],
              'send':['channel','recipients','text','course','speech'], 'judge':['course','source','dimension','quote','value']}
    optional={'send':['reply_to','source','intent','outcome'],'judge':['confidence']}
    if not ctx['handbooks_available']:
        props['notify']=enum(['none','handbook_release'])
        required['wait']=['notify']
    if ctx.get('discussion') or ctx.get('natural'):
        unread=[cid for cid in courses if 'handbook-'+cid not in ctx['read_handbooks']]
        if not unread and 'consult' in actions:actions.remove('consult')
        if ctx['trigger']=='final_review':actions=['wait','commit']
    branches=[]
    for action in actions:
        fields=['action','reason','concern',*required[action]]
        properties={k:props[k] for k in fields+optional.get(action,[])}
        properties['action']=enum([action])
        if action=='consult' and (ctx.get('discussion') or ctx.get('natural')):properties['course']=enum(unread)
        if ctx.get('natural') and action=='wait':
            properties.pop('notify',None)
            fields=[f for f in fields if f!='notify']
            targets=['reply','deadline_approaching']+([] if ctx['handbooks_available'] else ['handbook'])
            for key,rule in [('wait_for',enum(targets)),('wait_until',dict(type='integer'))]:
                branches.append(dict(type='object',properties=dict(properties,**{key:rule}),required=fields+[key],additionalProperties=False))
            continue
        if action=='commit':
            eligible=(ctx['eligible'] if ctx.get('peer_protocol') else [r['course'] for r in ctx['ranking'] if not r['excluded']])
            if not eligible:continue
            properties['course']=enum(eligible)
        if action=='send':
            for channel,minimum,maximum in [('direct',1,1),('multicast',2,len(ctx['state']['contacts'])),('group',0,0)]:
                if maximum<minimum:continue
                route=dict(properties,channel=enum([channel]),recipients=dict(props['recipients'],minItems=minimum,maxItems=maximum))
                route['speech']=enum(['question','statement'])
                route.pop('reply_to',None)
                route.pop('outcome',None)
                branches.append(dict(type='object',properties=route,required=fields,additionalProperties=False))
                questions=list(ctx['state'].get('questions',{}))
                if questions:
                    reply=dict(route,speech=enum(['reply']),reply_to=enum(questions),outcome=props['outcome'])
                    branches.append(dict(type='object',properties=reply,required=fields+['reply_to','outcome'],additionalProperties=False))
        else:branches.append(dict(type='object',properties=properties,required=fields,additionalProperties=False))
    if ctx.get('natural') and ctx.get('initial_act'):
        for branch in branches:
            branch['properties']['initial_reason']=dict(type='string')
            branch['properties']['explained_course']=dict(type='string',enum=[r['course'] for r in ctx['ranking']])
            branch['properties']['largest_score_term']=dict(type='string',enum=list(ctx['ranking'][0]['terms'])+['peer','conditional'])
            branch['required'].extend(['initial_reason','explained_course','largest_score_term'])
    if ctx.get('natural') and ctx['trigger']=='appraise' and ctx['state']['open_questions']:
        for branch in branches:
            branch['properties']['resolved_question']=enum(ctx['state']['open_questions'])
            branch['properties']['resolution_quote']=dict(type='string')
    return {'oneOf':branches}

def infer(ctx,prompt,cfg):
    schema=action_schema(ctx)
    messages=[dict(role='system',content=prompt),dict(role='user',content=json.dumps(ctx,ensure_ascii=False))]
    if ctx.get('trigger')=='appraise':
        messages[0]['content']+=f" You have just read evidence {ctx['source']}. Inspect that exact text. Keep or update your judgment, reply, or choose another valid action. Rereading the same edition yields no new evidence."
    if not ctx.get('handbooks_available'):
        messages[0]['content']+=' A wait response before release MUST contain action, reason, concern, and notify. Set notify to exactly "none" or "handbook_release".'
    else:
        messages[0]['content']+=' The handbooks are now released. Reading a handbook requires a consult action. A wait at this time has no notification field.'
    messages[0]['content']+=' Respond with one compact JSON object. Keep reason and concern to one sentence each.'
    if ctx.get('discussion_turn'):
        student=ctx['state']
        brief=dict(student=student['name'],priority=student['goal'],hours_available=student['free_hours'],
                   interests=student['profile']['interests'],career_goals=student['profile']['career_goals'],
                   first_choice=ctx['current_first_choice'],courses=ctx['courses'])
        instruction=('You are the student described below. Write a short first-person note naming your tentative course '
                     'and why you lean that way. Use only your own listed circumstances and the course descriptions. '
                     'A tentative choice can still involve doubts.')
        if ctx.get('source'):
            brief['received_note']=student['seen'][ctx['source']]['text']
            instruction+=(' Respond directly to the received note. Copy a short exact phrase into peer_quote. '
                          'In text, say in your own words how that consideration fits or conflicts with your own priority. '
                          'You may keep your choice. Do not copy the sender’s note.')
        else:
            instruction+=' This is an individual initial opinion. Describe your reasoning without attributing it to classmates.'
        if ctx.get('retry'):instruction+=' Correct the validation issue: '+ctx['retry']
        messages=[dict(role='system',content=instruction),dict(role='user',content=json.dumps(brief))]
    elif ctx.get('trigger')=='final_review':
        messages[0]['content']='Selection closes shortly. Commit to an eligible course or wait if still undecided. Explain your choice in English.'
    if cfg.get('diagnostic_condition') in ('B','C'):
        messages[0]['content']=messages[0]['content'].replace('When waiting for an announced handbook release, you can opt in to that one notification with notify=handbook_release. Otherwise wait silently. ','').replace(' A wait response before release MUST contain action, reason, concern, and notify. Set notify to exactly "none" or "handbook_release".','')
    if ctx.get('natural'):
        messages[0]['content']=('Roleplay the student. Choose one allowed action using your own goals and currently visible information. '
            'Contacts and relationship strengths, your usual sharing style and tentative first choice are listed. You may take no action. '
            'For wait, give the reason and either the absolute future minute or the event at which you would review. Timed reviews respect your personal review interval. Keep reasons to one sentence. Use a compact English JSON object. '
            'A concern is a specific remaining question, or an empty string. Use exact visible quotes for judge; higher workload means more demanding.')
        if ctx.get('initial_act'):messages[0]['content']+=' State its course ID in explained_course and the largest numerical contribution in largest_score_term. Explain your personal reasoning in initial_reason.'
        if ctx['trigger']=='deadline_approaching':messages[0]['content']+=' Time remaining, current ranking and unresolved questions are in the record.'
        if ctx['trigger']=='deadline_final':messages[0]['content']='Based on the information you have now, what would you choose? Commit to a course, defer the decision, or reserve your opinion. Give your reason.'
    if ctx.get('interface_v3'):
        actions=list(dict.fromkeys(b['properties']['action']['enum'][0] for b in schema['oneOf']))
        messages[0]['content']='Choose one available action based on your own current information. Return concise English JSON.\n'+'\n'.join(f'{a}: {interface.LABELS[a]}' for a in actions)
        if not ctx.get('peer_protocol') and (ctx.get('initial_act') or 'commit' in actions):
            messages[0]['content']+='\nFor initial explanations and submissions, report the displayed first course, ranking and largest score contribution. If choosing another course, explain the difference.'
    if ctx.get('peer_protocol') and ctx.get('task')=='appraise':
        messages[0]['content']+=' Evaluate the evidence identified by source. Copy peer_quote exactly from its text and give your own assessment_reason. If updating a dimension, value is your judgement from 0.0 to 1.0. Higher workload means more demanding. Use none to record an appraisal without updating a dimension. You may keep your leaning, doubt the claim, or leave it unprocessed.'
    if ctx.get('required_choice'):
        messages[0]['content'] += (' Choose a decision_evidence item belonging to your selected course. '
            'Name that course in your rationale and explain why the chosen evidence matters for you. '
            'Use reason for submission/reflection; for an appraisal distinguish decision_reason from assessment_reason. '
            'At the deadline select exactly one eligible course despite remaining uncertainty.')
    if ctx.get('course_grounded_appraisal'):
        messages[0]['content'] = (
            'Evaluate the source you actually read. In assessment_reason discuss that source and quote it exactly in peer_quote. '
            'For judge, course, source, quote, dimension and value refer to the evidence being assessed. '
            'Separately give your personal_leaning. It can remain the same or be empty. '
            'For that leaning select decision_evidence from its own course. In decision_reason explain in first person how that specific fact '
            'matters for your priorities. The structured ID already identifies the course. If the source concerns a different course, '
            'keep all commentary on that source in assessment_reason. Do not invent dates, grades or workload. '
            'With no leaning, leave decision_evidence and decision_reason empty. Return concise English JSON.')
    if cfg.get('question_step'):
        messages[0]['content']='List your current specific unanswered questions, if any, based on your visible information.'
        schema=dict(type='object',properties=dict(questions=dict(type='array',items=dict(type='string'))),required=['questions'],additionalProperties=False)
    if ctx.get('private_opening'):messages[0]['content']=peer.OPENING_PROMPT
    if ctx.get('record_tradeoff'):
        messages[0]['content']+=' Give your closest alternative and explain what separates these options for you. Identify what new evidence could change your mind.'
    if ctx.get('peer_protocol'):
        messages[0]['content']+=' Your previous private leaning is your own. Only cite what you read. Leave non_send_reason absent unless you have a specific reason for withholding.'
    if ctx.get('snapshot_judgement'):
        messages[0]['content']='Privately order every available course ID exactly once, most preferred first. Give your own reason from the visible information. Use English.'
    endpoint=os.environ.get('FMP_ENDPOINT','http://127.0.0.1:11434/v1').rstrip('/')
    from urllib.parse import urlsplit
    url=urlsplit(endpoint)
    if url.scheme!='http' or url.hostname not in ('localhost','127.0.0.1','::1') or url.path!='/v1':
        raise ValueError('Use a loopback model server')
    start=time.monotonic()
    if endpoint=='http://127.0.0.1:11434/v1' or os.getenv('FMP_INFERENCE_API')=='ollama':
        body=dict(model=cfg['model'],messages=messages,format=schema,think=False,stream=False,
                  options=dict(seed=cfg['seed'],temperature=cfg.get('temperature',.2),num_ctx=8192,num_predict=1024 if ctx.get('natural') else 400))
        if cfg.get('protocol')==peer.VERSION and check_request(body):raise ObserverLeak('observer fields in model request')
        response=httpx.post(endpoint[:-3]+'/api/chat',json=body,timeout=180,trust_env=False)
        response.raise_for_status()
        data=response.json()
        result=data['message']['content']
        finish=data.get('done_reason')
        usage=dict(prompt_tokens=data['prompt_eval_count'],completion_tokens=data['eval_count'],
                   total_tokens=data['prompt_eval_count']+data['eval_count'])
    else:
        body=dict(model=cfg['model'],messages=messages,guided_json=schema,max_tokens=1200 if ctx.get('natural') else 600,
                  seed=cfg['seed'],temperature=cfg.get('temperature',.2),chat_template_kwargs=dict(enable_thinking=False))
        if cfg.get('protocol')==peer.VERSION and check_request(body):raise ObserverLeak('observer fields in model request')
        response=httpx.post(endpoint+'/chat/completions',json=body,timeout=180,trust_env=False)
        response.raise_for_status()
        data=response.json();result=data['choices'][0]['message']['content'];usage=data.get('usage',{})
        finish=data['choices'][0].get('finish_reason')
    if cfg.get('protocol')==peer.VERSION:
        request=json.dumps(body,sort_keys=True,ensure_ascii=False)
        usage=dict(usage,request=body,request_sha256=hashlib.sha256(request.encode()).hexdigest(),
                   prompt_sha256=hashlib.sha256(messages[0]['content'].encode()).hexdigest(),
                   raw_output=result,finish_reason=finish)
    try:
        answer=json.loads(result)
        if not isinstance(answer,dict):raise ValueError('expected action object')
    except ValueError as exc:
        answer=dict(action='model_error',error=type(exc).__name__,finish_reason=finish,raw_output=result)
    return answer,usage,time.monotonic()-start


def validate_natural_action(ctx,answer):
    """Check the small schema vocabulary used by the action contract at the engine boundary."""
    def matches(value,rule):
        if 'enum' in rule and value not in rule['enum']:return False
        kind=rule.get('type')
        if kind=='string':return isinstance(value,str) and len(value)>=rule.get('minLength',0)
        if kind=='object':
            props=rule['properties']
            return (isinstance(value,dict) and set(rule['required'])<=value.keys()<=props.keys()
                    and all(matches(v,props[k]) for k,v in value.items()))
        if kind=='array':
            return (isinstance(value,list) and rule.get('minItems',0)<=len(value)<=rule.get('maxItems',len(value))
                    and all(matches(item,rule['items']) for item in value))
        if kind in ('integer','number'):
            if type(value) not in ((int,) if kind=='integer' else (int,float)):return False
            return rule.get('minimum',float('-inf'))<=value<=rule.get('maximum',float('inf'))
        return True
    if ctx.get('peer_protocol') and answer.get('action')=='judge':
        value=answer.get('value')
        if type(value) not in (int,float) or not 0<=value<=1:
            raise ValueError('judge.value must be a number from 0.0 to 1.0')
    for branch in action_schema(ctx)['oneOf']:
        props=branch['properties']
        if set(branch['required'])<=answer.keys()<=props.keys() and all(matches(v,props[k]) for k,v in answer.items()):
            return
    raise ValueError('action or fields outside the available options')
