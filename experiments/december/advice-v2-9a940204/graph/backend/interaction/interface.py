"""Action presentation for the third natural protocol."""
import copy
import random

VERSION='fmp-time-natural-3'
NOTICE='Official course handbooks for all four courses are now available to read.'
LABELS={'reflect':'State your current private leaning and why.', 'undecided':'Record that you are undecided.', 'other_topic':'Discuss something unrelated to course choice.', 'send':'Send a message to an available audience.','consult':'Read one available official course handbook.',
        'commit':'Submit your selection of one eligible course.','defer':'Defer making your current course selection.',
        'reserve':'Keep your opinion about course selection private.','wait':'Review your decision after a specified duration.',
        'none':'Take no further action at this opportunity.','judge':'Evaluate one claim using its visible source.',
        'read':'Open one delivered message from your inbox.','plan':'Schedule a later opportunity for a decision.'}

def setup(ctx,seed):
    ctx['interface_v3']=True
    minute=ctx['time']
    ctx['current_clock']=f'Day {1+minute//1440} {minute%1440//60:02}:{minute%60:02}'
    ctx['remaining_hours']=ctx['minutes_remaining']/60
    order=list(LABELS)
    random.Random(str(seed)).shuffle(order)
    ctx['option_order']=order

def schema(ctx,old):
    branches=[]
    final=ctx['trigger']=='deadline_final'
    for branch in old['oneOf']:
        b=copy.deepcopy(branch)
        fields=b['properties'];action=fields['action']['enum'][0]
        if action=='wait':
            if 'wait_until' not in fields:continue
            del fields['wait_until'];b['required'].remove('wait_until')
            fields['wait_for']={'enum':['reply','deadline_approaching']}
            for unit in ('wait_hours','wait_days'):
                item=copy.deepcopy(b)
                item['properties'][unit]={'type':'integer','minimum':1}
                item['required'].append(unit);branches.append(item)
        else:branches.append(b)
    if not final:
        for action in ('none','reserve','defer'):
            branches.append(dict(type='object',properties=dict(action=dict(enum=[action]),reason=dict(type='string')),
                                 required=['action','reason'],additionalProperties=False))
    course_ids=[] if ctx.get('peer_protocol') else [r['course'] for r in ctx['ranking']]
    for b in branches:
        f=b['properties'];action=f['action']['enum'][0]
        if not ctx.get('peer_protocol') and (ctx.get('initial_act') or action=='commit'):
            additions=dict(explained_course=dict(enum=course_ids),reported_rank_order=dict(type='array',items=dict(enum=course_ids),minItems=len(course_ids),maxItems=len(course_ids)),
                largest_score_term=dict(enum=list(ctx['ranking'][0]['terms'])+['conditional','peer']))
            if ctx.get('initial_act'):additions['initial_reason']=dict(type='string')
            if action=='commit':f['deviation_reason']=dict(type='string')
            f.update(additions)
            b['required']+= [k for k in additions if k not in b['required']]
    branches.sort(key=lambda b:ctx['option_order'].index(b['properties']['action']['enum'][0]))
    return {'oneOf':branches}

def explanation(ctx,answer):
    ranks=ctx['ranking'];top=ranks[0]
    terms=dict(top['terms'],peer=top['peer'],conditional=top['conditional'])
    mismatch=(answer.get('reported_rank_order')!=[r['course'] for r in ranks] or answer.get('explained_course')!=top['course']
              or terms.get(answer.get('largest_score_term'))!=max(terms.values()))
    return dict(explanation_inconsistency=mismatch,python_first=top['course'],reported_first=answer.get('explained_course'),
                deviates=answer.get('action')=='commit' and answer.get('course')!=top['course'],
                deviation_reason=answer.get('deviation_reason',''))
