"""Natural choices under survey marginals and an explicitly synthetic calendar."""
import random

from .population import ranking

VERSION = 'fmp-time-natural-2'
Q9 = [(0,0),(1,2),(3,5),(6,10),(11,15)]
Q9_COUNTS = [5,27,35,5,2]
Q8 = {'handbook':[1,2,17,35,19], 'grades':[1,0,8,40,25], 'past exams':[1,3,11,41,18],
      'older students':[1,2,11,50,10], 'classmates':[1,4,29,35,5], 'student group':[2,6,36,27,3],
      'first class':[1,0,11,40,22]}
Q12 = dict(workload=39,assessment=33,new_peer_information=12,interest_or_career=11,conflict_only=5)
NO_QUESTION = 'No specific question at present.'


def initialize_profiles(agents,courses,seed):
    rng=random.Random(f'{VERSION}:{seed}')
    scenario=f'natural-campus-{seed}'
    for aid,s in agents.items():
        pick=lambda values,weights:rng.choices(values,weights=weights,k=1)[0]
        band=pick(Q9,Q9_COUNTS)
        target=rng.randint(*band)
        people=rng.sample([x for x in agents if x!=aid],min(target,len(agents)-1))
        s['contacts']={x:pick([.3,.6,.9],[2,3,5] if s['sharing_style']=='mainly with close friends' else [3,4,3]) for x in people}
        s['relationship_type']={x:'friend' if v==.9 else 'classmate' if v==.6 else 'weak contact' for x,v in s['contacts'].items()}
        s['q9_band']='10+' if band==Q9[-1] else str(band)
        s['target_contacts']=target
        s['source_trust']={k:pick(range(1,6),v) for k,v in Q8.items()}
        s['reconsider_source']=pick(['older example','friend','several peers','rarely'],[39,13,11,11])
        s['history']=pick(['changed','maintained','unaffected','inexperienced'],[36,31,1,6])
        # Two systematic draws, 50 units apart. Each category spans <50 units,
        # so counts/50 are inclusion probabilities without inferring joint responses.
        options=list(Q12)
        rng.shuffle(options)
        slots=[key for key in options for _ in range(Q12[key])]
        offset=rng.randrange(50)
        s['week_one_triggers']=[slots[offset],slots[offset+50]]
        s['threshold']={'changed':.45,'maintained':.55,'unaffected':.65,'inexperienced':.5}[s['history']]
        s['threshold']+=.1*(s['reconsider_source']=='rarely')
        rhythm=rng.randint(5,160)
        s['check_delay']=int(rhythm+6*(16-s['free_hours'])+40*(1-s['profile']['risk_tolerance']))
        s['review_interval']=rng.randint(240,960)+s['check_delay']
        s['origin']='Synthetic student. Survey marginals, scenario assumptions and their mappings are listed in origins.'
        s['scenario_id']=scenario
        s['scenario_seed']=seed
        s['origins']={'q9_band':'survey_aggregate Q9 n=74','sharing_style':'survey_aggregate Q10 n=74',
            'source_trust':'survey_aggregate Q8 n=74','history':'survey_aggregate Q4 n=74',
            'reconsider_source':'survey_aggregate Q11 n=74','week_one_trigger_marginals':'survey_aggregate Q12 n=50, two selections',
            'week_one_trigger_pair':'synthetic','threshold_and_trust_mapping':'researcher_assumption',
            'contact_counts_within_bands_and_cap15':'researcher_assumption','relationships':'synthetic',
            'check_delay':'synthetic','review_interval':'synthetic','prior_information':'synthetic',
            'initial_questions':'synthetic','known_intentions':'synthetic'}
        questions=[]
        for c in rng.sample(courses,rng.randrange(3)):
            detail=rng.choice(['weekly project workload','exam format','presentation schedule'])
            questions.append(f"What is the {detail} for {c['name']}?")
        s['open_questions']=questions
        s['question']=' '.join(questions) or NO_QUESTION
        for c in rng.sample(courses,rng.randrange(3)):
            source=pick(['firsthand','relayed','public'],[6,3,1])
            text={'firsthand':'A senior who took this course last year personally found the assignments time-consuming.',
                  'relayed':'A classmate relayed a previous student’s account of frequent assignments last year.',
                  'public':'Last year’s published course outline listed written assignments.'}[source]
            key=f"prior-{aid}-{c['id']}"
            s['seen'][key]=dict(course=c['id'],text=text,root=key,sender='past experience',source_type=source,
                                 year='previous academic year',origin='synthetic',scenario_id=scenario,seed=seed,read=-1)
    for aid,s in agents.items():
        friends=[x for x in s['contacts'] if s['relationship_type'][x]=='friend']
        if friends and rng.random()<.4:
            friend=rng.choice(friends)
            # Freeze the friend's private pre-network ranking, independent of iteration order.
            course=ranking(dict(agents[friend],known_intentions={}),courses,0)[0]['course']
            t=-rng.randint(15,4*1440)
            s['known_intentions'][friend]=dict(course=course,strength=.5,source='pre-opening observation',
                sent=t,last_observed_at=t,intent_status='considering',origin='synthetic',scenario_id=scenario,seed=seed)


def evidence_weight(state,evidence,dimension):
    """Numeric interpretation of marginals is a researcher assumption, not a survey estimate."""
    sender=evidence.get('sender')
    typ=evidence.get('source_type')
    source=('older students' if typ=='firsthand' else 'handbook' if sender=='handbook' or typ=='public'
            else 'student group' if evidence.get('channel')=='group' else 'classmates')
    trust=state['source_trust'][source]/5
    preference=state['reconsider_source']
    roots={e['root'] for e in state['seen'].values() if e.get('course')==evidence['course'] and e.get('sender') in state['contacts']}
    preferred=((preference=='older example' and typ=='firsthand') or
               (preference=='friend' and state['relationship_type'].get(sender)=='friend') or
               (preference=='several peers' and len(roots)>=2))
    trigger={'career':'interest_or_career','interest':'interest_or_career','teaching':'assessment','peer':'new_peer_information'}.get(dimension,dimension)
    aligned=trigger in state['week_one_triggers'] or (sender in state['contacts'] and 'new_peer_information' in state['week_one_triggers'])
    threshold=state['threshold']-.08*preferred-.05*aligned+.05*('conflict_only' in state['week_one_triggers'])
    return trust,round(threshold,3)


def extend_context(ctx,s,cfg):
    v=ctx['state']
    for k in ('q9_band','target_contacts','open_questions','check_delay','review_interval','threshold','reconsider_source','week_one_triggers'):
        v[k]=s[k]
    ctx['natural']=True
    ctx['minutes_remaining']=cfg['days']*1440-ctx['time']
    ctx['tentative_first']=ctx['ranking'][0]['course']
    ctx['read_handbooks']={key:'read; no update' for key in s['seen'] if key.startswith('handbook-')}
    ctx['handbooks_available']=ctx['time']>=1440+s['check_delay']
    ctx['group_available']=s['target_contacts']>0
    if 'initial_position' in s:v['initial_position']=s['initial_position']


def wait_time(answer,ctx,s):
    now=ctx['time'];end=ctx['calendar']['selection_deadline']
    if not str(answer.get('reason','')).strip():raise ValueError('missing wait reason')
    if ('wait_until' in answer)==('wait_for' in answer):raise ValueError('specify one wait target')
    if 'wait_until' in answer:
        requested=answer['wait_until']
        if type(requested) is not int:raise ValueError('wait_until must be a minute')
    else:
        target=answer['wait_for']
        if target=='handbook' and not ctx['handbooks_available']:requested=1440+s['check_delay']
        elif target=='reply':requested=now+s['review_interval']
        elif target=='deadline_approaching':requested=next((t for t in ctx['calendar']['reminders'] if t>now),end)
        else:raise ValueError('unavailable wait target')
    lower=now+s['review_interval'] if 'wait_until' in answer else now+1
    return requested,min(end,max(lower,requested))
