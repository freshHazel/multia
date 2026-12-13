"""Build and persist the actual model-visible menu and evidence."""
import json
import random
import time
from urllib.parse import urlsplit

import httpx

from ..decision import constraints
from ..interaction.population import PERSONAL_TRAITS
from .situation import BASIS, CONFIDENCE, sender_context
from .preference import FACTORS, STUDY_PLANS, check_comparison
from . import year3
from ..interaction.request_audit import check_request

LABELS = {'share_group':'Share an account with the student group.', 'share_contact':'Share an account privately with a contact.','send':'Send a message to someone available.', 'consult':'Look up one available course handbook.',
          'wait':'Revisit this choice at a later time.', 'submit':'Submit your choice of one course.',
          'defer':'Defer your choice at the deadline.', 'hold':'Keep your decision open for now.', 'none':'Take no action on this occasion.',
          'read':'Open one message in your inbox.'}
TEXT = dict(type='string', minLength=1)
DIMS = ['interest','career','teaching','workload','grade','assessment','team','peer']


def enum(values):
    return dict(enum=list(values))


def fields(**properties):
    return dict(type='object',properties=properties,required=list(properties),additionalProperties=False)


def prepare(cards, state, event, cfg):
    t, actor, kind, payload = (event[k] for k in ('t','actor','kind','payload'))
    cards=sorted(cards,key=lambda c:state['course_order'].index(c['id']))
    eligible=[c['id'] for c in cards if not constraints(state['profile'],c)]
    context=dict(student=actor,minute=t,task=kind,goal=state['goal'],free_hours=state['free_hours'],
                 profile={k:state['profile'][k] for k in ('interests','career_goals','unavailable_slots','academic_stage')},
                 private_leaning=state.get('personal_leaning',''),questions=state['open_questions'])
    prompt='Act as this student. Use only your visible information. Keep answers brief.'
    context['eligible']=eligible
    context['handbook_notice']=state.get('last_notice')
    context['deadline_minute']=cfg['days']*1440+1020
    required_choice = cfg.get('require_deadline_choice', False)
    submission_open = cfg.get('submission_open_minute')
    deliberating = submission_open is not None and t<submission_open
    if required_choice:
        context['selection_rule'] = 'You must submit exactly one eligible course by the deadline. Your submission is final.'
        if state.get('choice'):
            context['submitted_course'] = state['choice']
    if submission_open is not None:
        context['submission_open_minute'] = submission_open
        context['submission_available'] = not deliberating and not state.get('choice')
        prompt += (' Before formal submission opens, your course preference is provisional. Use the time '
                   'to consider any remaining questions and decide whether to look for information.')
    context['source_trust']=state['source_trust']
    context['previous_experience']=state['history']
    context['risk_tolerance']=state['profile']['risk_tolerance']
    if cfg.get('profile_version',1)>=2:
        context['profile'].update({key:state['profile'][key] for key in ('major','completed_courses','max_credits', *PERSONAL_TRAITS)})
        prompt+=' Your numeric traits run from 0 (low) to 1 (high). Use them when weighing your options.'
    if cfg.get('cohort') in year3.COHORTS:
        context['own_estimated_marks_out_of_100']=year3.decision_context(state)
        prompt += (' These are your uncertain personal estimates of marks. Weigh expected marks according to '
                   'your own priorities along with interests and other tradeoffs. Revise your view if justified.')
    dynamic = cfg.get('profile_version',1) >= 3
    comparing = cfg.get('profile_version') == 4 and 'current_comparison' in state and not state.get('choice')
    if comparing:
        context['current_comparison'] = state['current_comparison']
        prompt += ' Use your own current comparison and any still relevant reasons when choosing your next step.'
    if dynamic:
        current = state['situation']
        context['usual_weekly_hours'] = state['free_hours']
        context['free_hours'] = current['available_hours']
        context['availability_reason'] = current['availability_reason']
        context['minutes_to_deadline'] = context['deadline_minute'] - t
        context['course_confidence'] = current['course_confidence']
        context['last_situation_review'] = current['last_change']
        prompt += (' Your traits describe your usual preferences. Weigh your current free hours, '
                   'course confidence, remaining questions and time before the deadline in this decision. '
                   'You may keep your current view.')
    if cfg.get('recall_appraisals') and not state.get('choice') and kind in ('opportunity', 'deadline_final', 'private_reconsideration', 'inbox_window'):
        assessments = {}
        for course in eligible:
            for dimension, belief in state['beliefs'][course].items():
                if 'updated' in belief and belief.get('source') in state['seen']:
                    assessments.setdefault(course, {})[dimension] = {
                        key: belief[key] for key in ('value', 'source', 'quote', 'tentative') if key in belief}
        if assessments:
            context['my_assessed_course_attributes'] = assessments
            prompt += (' These are your own assessments after reading the cited material. Values run from '
                       '0 to 1. Higher workload means more demanding. Compare eligible options against '
                       'your priorities now. You can keep or change your preference.')
    if state.get('private_review') and cfg.get('scheduled_private_review',True):
        context['own_recent_review']=state['private_review']
    if payload.get('retry'):
        context['previous_response_error']=payload.get('error','Invalid response format')
    if kind=='private_reconsideration':
        context['own_opening']=state['private_opening']
        context['previous_private_review']=state.get('private_review')
        context['read_material']={key:item['text'] for key,item in state['seen'].items()}
        context['course_names']={c['id']:c['name'] for c in cards}
        schema=fields(leaning=enum(['',*(c['id'] for c in cards)]),reason=TEXT,
                      questions=dict(type='array',items=TEXT),confidence=enum(['uncertain','tentative','confident']))
        prompt+=' Review your decision at the time you requested. Record your current leaning, reasons and unresolved questions.'
        if dynamic:
            prompt+=' For a named course, confidence describes how sure you feel about your assessment of it.'
    elif kind in ('appraise','appraisal_fallback'):
        src=state['seen'][payload['source']]
        context['source']={k:src.get(k) for k in ('text','source_type','year','sender','course')}
        context['source_id']=payload['source']
        if dynamic and src['source_type']=='peer statement':
            context['sender_context'] = sender_context(state, src)
            prompt += (' Judge each claim in light of what this sender actually says, your relationship '
                       'and any relevant course background you know. Distinguish claimed personal experience, '
                       'relayed information, opinion and unclear origin. Consider whether it applies to you.')
        if kind=='appraisal_fallback':
            schema=fields(reason=TEXT)
            prompt+=' Describe briefly what remains uncertain about this evidence.'
        else:
            context['eligible_courses']={c['id']:c['name'] for c in cards if c['id'] in eligible}
            dimensions=['unchanged']
            if src.get('course') or (cfg.get('evidence_gate') and src.get('courses')):
                dimensions.extend(d for d in DIMS if d!='peer')
                if src.get('intent') and src.get('sender') in state['contacts']:dimensions.append('peer')
            if cfg.get('appraisal_protocol')=='v2':
                from .appraisal_v2 import contract
                if cfg.get('evidence_gate'):
                    context['evidence_gate']=True
                schema, instruction = contract(context,dimensions)
                prompt += instruction
                if cfg.get('source_first_appraisal'):
                    prompt += (' For each claim, first identify the sentence or sentences in read_sentences '
                               'whose content you are evaluating. Put their exact IDs in its '
                               'evidence_ids even when you disagree or are unsure. One claim is sufficient '
                               'when the source contains only one claim. Put remaining personal questions '
                               'in questions; your own goals and questions do not supply evidence IDs.')
            else:
                claim=fields(assessment=enum(['accept','partly_accept','doubt','reject','unresolved']),
                             quote=TEXT, dimension=enum(dimensions), value=enum([0,0.25,0.5,0.75,1]),
                             applicability=TEXT)
                if 'sender_context' in context:
                    claim['properties']['reported_basis'] = enum(BASIS)
                    claim['required'].append('reported_basis')
                schema=fields(claims=dict(type='array',items=claim,minItems=1,maxItems=4),
                              leaning=enum(['',*eligible]), reason=TEXT, questions=dict(type='array',items=TEXT))
                prompt+=' Evaluate distinct claims separately. Copy each quote exactly from the source. Explain its applicability to you. Use unchanged for a claim you do not adopt. Higher workload means more demanding. Record your current leaning and remaining questions.'
            if dynamic:
                named = list(dict.fromkeys(c for c in [src.get('course'), *src.get('courses', [])]
                                           if c in state['situation']['course_confidence']))
                options = [fields(course=enum(['']),level=enum(['keep']))]
                if named:
                    options.append(fields(course=enum(named),level=enum(['keep', *CONFIDENCE])))
                schema['properties']['course_confidence_review'] = dict(oneOf=options)
                schema['required'].append('course_confidence_review')
                prompt += (' Report how sure you now feel about assessing one course mentioned in the source. '
                           'Use keep if this evidence repeats what you know or leaves your confidence unchanged. '
                           'Use an empty course for no course-specific review. Explain your judgement in reason.')
            if comparing and 'sender_context' in context:
                from .appraisal_v2 import sentences
                context['comparison_sentences'] = {i:v['text'] for i,v in sentences(payload['source'],src['text']).items()}
                context['previous_reads_from_same_root'] = [key for key,item in state['seen'].items()
                    if key!=payload['source'] and item.get('root')==src['root']]
                fixed_factors = cfg.get('comparison_format')=='fixed_factors'
                factor_fields = ({factor:enum(['not_relevant','relevant']) for factor in FACTORS if factor!='studying_together'}
                                 if fixed_factors else
                                 {'factors':dict(type='array',maxItems=len(FACTORS),items=enum(FACTORS))})
                schema['properties']['comparison'] = fields(effect=enum(['maintain','revise']), **factor_fields,
                    study_plan=enum(STUDY_PLANS),
                    alternative=enum(['',*eligible]), citation=enum(context['comparison_sentences']))
                schema['required'].append('comparison')
                prompt += (' Compare your earlier first choice with its alternative. Does a specific claim change '
                    'what you think a course offers, what matters to you for this choice, or the value of studying '
                    'together? Distinguish a suggestion from a confirmed arrangement. A single personally relevant '
                    'claim can outweigh the original tradeoff; repeated reports of one source supply no independent '
                    'confirmation. You may strengthen or reverse a reason, switch, stay undecided, or keep both '
                    'options and reasons. For revise, name the affected factors and state your new tradeoff in reason. '
                    'For studying_together, record whether an arrangement is suggested, reported confirmed, '
                    'or unclear; otherwise use not_applicable. For maintain, copy your prior options. Cite one evaluated sentence. Use leaning for your '
                    'present first choice and alternative for a distinct runner-up or empty if none.')
                if fixed_factors:
                    prompt += (' Set course_understanding and current_priorities separately to relevant or not_relevant. '
                               'Study_plan alone records studying together. If revising, at least one factor must apply.')
    else:
        context.update(courses=[{k:c[k] for k in ('id','name','description','slots','credits','prerequisites','handbook_directory')} for c in cards],
                       evidence={k:{f:e.get(f) for f in ('text','year','source_type','course','sender')} for k,e in state['seen'].items()},
                       own_experience=state['prior_experience'], contacts=state['contacts'],
                       contact_background=state['contact_background'],known_intentions=state['known_intentions'],
                       sharing_style=state['sharing_style'])
        if kind=='private_opening':
            schema=fields(course=enum(['',*eligible]),alternative=enum(eligible),reason=TEXT,tradeoff=TEXT,
                          questions=dict(type='array',items=TEXT),confidence=enum(['uncertain','tentative','confident']))
            prompt+=' Form your private leaning. Give a different closest alternative, the trade-off and any remaining questions.'
            if dynamic:
                prompt+=' For a named course, confidence describes how sure you feel about your assessment of it.'
        else:
            inbox=state.get('previews',{})
            context['inbox']=[dict(id=i,**p) for i,p in inbox.items()]
            if kind=='share_opportunity':
                targets=list(state['contacts'])
                actions=['share_group','none']+(['share_contact'] if targets else [])
                context['group_available']=True
                context['my_shareable_accounts']=[{k:r[k] for k in ('course','topic','text','source_type')}
                    for r in state['seen'].values() if r['source_type'] in ('relayed','firsthand')]
                prompt+=' You hold the account(s) in my_shareable_accounts. You may share a concrete detail with the student group or with one contact, or decide not to share. Attribute a relayed account to the student who told you. Use your own words.'
            elif kind in ('encounter','reply_opportunity'):
                target=payload['partner']
                context['present_contact' if kind=='encounter' else 'reply_to_sender']=target
                if kind=='reply_opportunity':
                    context['responding_to']=state['seen'][payload['source']]['text']
                    if cfg.get('reply_notifications'):
                        prompt += (' If you reply to a course question, address what the person asked using '
                                   'what you personally know or have read. Distinguish your own experience '
                                   'from secondhand information. You may decline or say you do not know.')
                if cfg.get('peer_experience') in ('relayed','mixed'):
                    from .network_experiences import relevant
                    context['my_relevant_experience']=relevant(state,context.get('responding_to',''))
                    prompt+=' If you reply, share relevant specifics if you hold them. Identify firsthand or relayed details. If you do not know, say so.'
                targets=[target];actions=['send','none']
                if kind=='reply_opportunity' and cfg.get('group_reply_choice') and state['seen'][payload['source']]['channel']=='group':
                    targets = ['student_group'] + ([target] if target else [])
                    context['reply_destinations'] = {'student_group': 'Public reply to the student group'}
                    if target:
                        context['reply_destinations'][target] = 'Private reply to the sender'
            elif kind=='deadline_final':
                actions=['submit'] if required_choice else ['submit','hold','defer','none']
                targets=[]
            elif kind=='inbox_window' and (deliberating or payload.get('source')=='reply_notification'):
                actions=['read','none']
                targets=[]
                prompt+=' At this inbox check, choose whether to open one message from its preview or leave the inbox as it is.'
            else:
                targets=list(state['contacts'])
                if cfg['stage']!='isolation':targets+=['student_group']
                else:targets=[]
                actions=['wait','hold','none','submit']
                if deliberating or required_choice and (state.get('choice') or t >= context['deadline_minute']):
                    actions.remove('submit')
                if targets:actions.append('send')
                if inbox:actions.append('read')
                if state.get('handbook_available') and any('handbook-'+cid not in state['seen'] for cid in eligible):actions.append('consult')
            rng=random.Random(f"{cfg['seed']}:{actor}:{t}:{kind}:{payload.get('source','')}")
            rng.shuffle(actions)
            context['menu']=[dict(action=a,description=LABELS[a]) for a in actions]
            branches=[]
            for action in actions:
                extra={}
                if action=='share_group':extra=dict(text=TEXT,reason=TEXT)
                if action=='share_contact':extra=dict(text=TEXT,to=enum(targets),reason=TEXT)
                if kind=='share_opportunity' and action=='none':extra=dict(reason=TEXT)
                if action=='send':extra=dict(to=enum(targets),text=TEXT)
                if action=='read':extra=dict(message=enum(inbox))
                if action=='consult':extra=dict(course=enum(c for c in eligible if 'handbook-'+c not in state['seen']))
                if action=='submit':extra=dict(course=enum(eligible),reason=TEXT)
                if action=='submit' and cfg.get('submission_evidence'):
                    ids=[key for key,row in state['seen'].items() if row.get('source_type') in ('official','peer statement') and row['read']<t]
                    revised = cfg.get('submission_citation_revision') == 2
                    if revised:
                        ids = submission_sources(state['seen'], actor, t)
                    context['eligible_submission_evidence']=ids
                    if revised and not ids:
                        branches.append(fields(action=enum([action]), **extra))
                        continue
                    extra['evidence_used']=dict(type='array',maxItems=min(4,len(ids)),items=enum(ids) if ids else dict(type='string'))
                    if revised:
                        prompt+=' When submitting, list up to four eligible sources you used, including any account you personally hold, or give an empty list.'
                    else:
                        prompt+=' When submitting, name up to four previously read sources you actually used, or give an empty list.'
                if action=='wait':
                    for unit,limit in [('wait_hours',120),('wait_days',5)]:
                        branch=fields(action=enum([action]),reason=TEXT,**{unit:dict(type='integer',minimum=1,maximum=limit)})
                        branch['properties']['wait_for']=enum(['reply','deadline_approaching','personal_review'])
                        branches.append(branch)
                    continue
                branch=fields(action=enum([action]),**extra)
                if action in ('hold','none','defer'):
                    branch['properties']['reason']=TEXT
                branches.append(branch)
            if dynamic:
                for branch in branches:
                    branch['properties']['reason'] = TEXT
                    if 'reason' not in branch['required']:
                        branch['required'].append('reason')
                prompt += ' Briefly explain what mattered for the action you chose in reason.'
            schema=branches[0] if len(branches)==1 else dict(oneOf=branches)
            if 'send' in actions and cfg.get('peer_experience') in ('relayed','mixed'):
                from .network_experiences import relevant
                held=relevant(state,'')
                if held:
                    context['my_shareable_accounts']=[{key:row[key] for key in ('course','topic','text','source_type')} for row in held]
                    prompt+=' You may volunteer a concrete detail from my_shareable_accounts to a contact or the group. Attribute a relayed account to the student who told you. You decide whether to share.'
            if 'send' in actions:
                if cfg.get('group_reply_choice') and 'student_group' in targets:
                    prompt+=' Sending to student_group posts publicly. A student ID addresses one person privately.' if len(targets)>1 else ' Sending to student_group posts publicly.'
                else:
                    prompt+=' You may ask the other person a question.'
    if comparing and kind in ('private_reconsideration','appraise') and 'comparison_sentences' not in context:
        active = state['current_comparison']['active_peer_reasons']
        if active:
            schema['properties']['retire_peer_reasons']=dict(type='array',maxItems=len(active),items=enum(active))
            schema['required'].append('retire_peer_reasons')
            prompt+=' List previously retained peer factors you now set aside; use an empty list if all still apply.'
    request = dict(messages=[dict(role='system',content=prompt),dict(role='user',content=json.dumps(context,ensure_ascii=False))],
                   schema=schema,seed=cfg['seed'])
    # Evaluation metadata stays outside the model-visible prompt and transport body.
    if context.get('appraisal_protocol') == 'v2' and 'appraisal_validation_revision' in cfg:
        request['appraisal_validation_revision'] = cfg['appraisal_validation_revision']
    return request


def matches(rule, obj):
    if 'oneOf' in rule:
        return sum(matches(r,obj) for r in rule['oneOf'])==1
    if 'enum' in rule:
        return not isinstance(obj,bool) and obj in rule['enum']
    if rule['type']=='object':
        return isinstance(obj,dict) and set(rule['required'])<=obj.keys()<=rule['properties'].keys() and all(
            matches(rule['properties'][k],v) for k,v in obj.items())
    if rule['type']=='array':
        return isinstance(obj,list) and rule.get('minItems',0)<=len(obj)<=rule.get('maxItems',len(obj)) and all(matches(rule['items'],v) for v in obj)
    if rule['type']=='integer':
        return type(obj) is int and rule['minimum']<=obj<=rule['maximum']
    if rule['type']=='number':
        return type(obj) in (int,float) and rule['minimum']<=obj<=rule['maximum']
    return isinstance(obj,str) and bool(obj.strip())


def submission_sources(seen, actor, minute):
    return [key for key,row in seen.items()
            if (row.get('source_type') in ('official','peer statement') and 0 <= row['read'] < minute)
            or (key == 'experience-'+actor and row.get('source_type') in ('firsthand','relayed'))]


def submission_citations(response, request):
    context = json.loads(request['messages'][1]['content'])
    if 'eligible_submission_evidence' not in context:
        raise ValueError('submission outside available options')
    eligible = context['eligible_submission_evidence']
    raw = response.get('evidence_used', [])
    if not isinstance(raw, list) or not all(isinstance(item, str) for item in raw):
        raise ValueError('expected a list of citation IDs')
    unique = list(dict.fromkeys(raw))
    invalid = [item for item in unique if item not in eligible]
    clean = dict(response)
    if eligible:
        clean['evidence_used'] = [item for item in unique if item in eligible]
    else:
        clean.pop('evidence_used', None)
    audit = dict(submission_evidence_raw=raw, submission_evidence_deduplicated=len(raw)-len(unique),
                 submission_evidence_invalid=invalid)
    return clean, audit


def validate(request, response):
    ctx=json.loads(request['messages'][1]['content'])
    if ctx.get('appraisal_protocol')=='v2':
        from .appraisal_v2 import evaluate
        result=evaluate(request,response,1)
        if not result['adopted']:raise ValueError(','.join(result['error_codes']))
        return
    if not matches(request['schema'],response):
        raise ValueError('response outside available options or required fields')
    if response.get('action')=='submit' and 'eligible_submission_evidence' in ctx:
        ids=response.get('evidence_used', [])
        if len(set(ids))!=len(ids) or not set(ids)<=set(ctx['eligible_submission_evidence']):
            raise ValueError('invalid submission citation')
    if ctx['task']=='private_opening' and response['course']==response['alternative']:
        raise ValueError('closest alternative matches first choice')
    if ctx['task']=='appraise':
        for claim in response['claims']:
            if claim['dimension']!='unchanged' and claim['assessment'] not in ('accept','partly_accept'):
                raise ValueError('belief update requires an accepted claim')
            if claim['quote'] not in ctx['source']['text']:
                raise ValueError('quote absent from the read source')
            course=ctx['source']['course']
            for cid,name in ctx['eligible_courses'].items():
                if course and cid!=course and name.lower() in claim['quote'].lower() and claim['dimension']!='unchanged':
                    raise ValueError('claim explicitly names a different course')
        if 'comparison_sentences' in ctx:
            sentence=ctx['comparison_sentences'][response['comparison']['citation']]
            cited=any(claim['quote'] in sentence or sentence in claim['quote'] for claim in response['claims'])
            error=check_comparison(ctx,response,[response['comparison']['citation']] if cited else [])
            if error:raise ValueError(error)


class Transport:
    def __init__(self, cfg):
        self.cfg=cfg
        self.url=cfg['endpoint'].rstrip('/')
        parts=urlsplit(self.url)
        if parts.scheme!='http' or parts.hostname not in ('localhost','127.0.0.1','::1'):
            raise ValueError('Model endpoint must be loopback HTTP')

    def __call__(self, request):
        cfg=self.cfg
        ollama=cfg['provider']=='ollama'
        body=dict(model=cfg['model'],messages=request['messages'])
        if ollama:
            body.update(format=request['schema'],think=False,stream=False,options=dict(seed=request['seed'],temperature=0,num_ctx=8192,num_predict=512))
        else:
            body.update(guided_json=request['schema'],temperature=0,seed=request['seed'],max_tokens=512,
                        chat_template_kwargs=dict(enable_thinking=False))
        from .sampling import wire_seed
        options=body['options'] if ollama else body
        options['temperature']=cfg.get('temperature',0)
        options['seed']=wire_seed(request['seed'],cfg.get('sampling_seed'))
        if options['temperature']>0:
            options['top_p']=cfg.get('top_p',1.)
        if not ollama and cfg.get('compact_advice_json'):
            from .compact_reply import compact_pattern
            body['guided_regex'] = compact_pattern(body.pop('guided_json'))
            body['max_tokens'] = 900
        if json.loads(request['messages'][1]['content']).get('appraisal_protocol')=='v2':
            from .appraisal_v2 import MAX_TOKENS
            if ollama:body['options']['num_predict']=MAX_TOKENS
            else:body['max_tokens']=MAX_TOKENS
        if check_request(body):raise ValueError('observer-only data in student request')
        start=time.monotonic()
        meta={'request':body,'finish_reason':None}
        try:
            r=httpx.post(self.url+('/api/chat' if ollama else '/v1/chat/completions'),json=body,timeout=180,trust_env=False)
            r.raise_for_status();d=r.json()
            meta['finish_reason']=d.get('done_reason') if ollama else d['choices'][0].get('finish_reason')
            raw=d['message']['content'] if ollama else d['choices'][0]['message']['content']
            meta['raw_output']=raw
            meta['total_tokens']=d.get('prompt_eval_count',0)+d.get('eval_count',0) if ollama else (d.get('usage') or {}).get('total_tokens')
            if not isinstance(raw,str):
                raise ValueError('missing response text')
            response=json.loads(raw)
            if not isinstance(response,dict):
                raise ValueError('decision must be a JSON object')
        except (httpx.HTTPError,ValueError,KeyError,IndexError) as exc:
            response=dict(error=f'{type(exc).__name__}: {str(exc)[:200]}')
        return response,meta,time.monotonic()-start
