"""Survey Q3 marginal counts (73 valid multi-select responses); all numeric policies are synthetic."""
import random
from ..decision import constraints
from ..domain import Course, Profile
from .design import COURSES, NAMES

GOALS = dict(GPA=43, interest=20, employment=34, exploration=14, balance=12, other=1)
DIMENSIONS = ('interest','career','teaching','workload','grade','assessment','team')

def population(n, seed):
    rng = random.Random(seed)
    courses = [Course(id=str(i),code=f'OPT{i}',name=name,description=text,topics=[topic],
                      slots=[str(i)],source='synthetic public card').model_dump()
               for i,(name,topic,text) in enumerate(COURSES,1)]
    agents = {}
    ids = [f'S{i+1:02}' for i in range(n)]
    for i, aid in enumerate(ids):
        goal = rng.choices(list(GOALS),weights=list(GOALS.values()))[0]
        profile = Profile(academic_stage=rng.choice([2,3]),unavailable_slots=rng.sample(['1','2','3','4'],rng.randrange(2))).model_dump()
        weights = {k:rng.uniform(.4,1) for k in DIMENSIONS}
        weights[{'GPA':'grade','employment':'career','balance':'workload'}.get(goal,'interest')] += .6
        contacts = {other:rng.choice([.3,.6,.9]) for other in rng.sample([x for x in ids if x!=aid],min(n-1,6))}
        agents[aid] = dict(name=NAMES[i%20]+' '+['Reed','Stone','Hill','Park'][i//20],goal=goal,
            origin='Synthetic profile; goal sampled proportional to Q3 mentions; all other parameters researcher assumptions',
            profile=profile,free_hours=rng.randint(3,16),weights=weights,contacts=contacts,peer_weight=rng.uniform(0,.15),
            beliefs={c['id']:{k:dict(value=rng.uniform(.3,.7),source='synthetic prior',unknown=True) for k in DIMENSIONS} for c in courses},
            known_intentions={},seen={},inbox=[],question='',commitment='considering',actions=0)
    traits=random.Random(f'{seed}:survey-traits')
    for agent in agents.values():
        topic=traits.choice(courses)['topics'][0]
        agent['profile']['interests']=[topic]
        agent['profile']['career_goals']=[traits.choice(courses)['topics'][0]]
        agent['profile']['risk_tolerance']=round(traits.uniform(.15,.85),2)
        agent['prior_experience']=traits.choice(['Written feedback helped me on a previous assignment.',
            'I struggled to coordinate a previous group deliverable.', 'A project helped me discover an interest.',
            'I have little experience choosing electives.'])
        for c in courses:
            for dim,targets in [('interest',agent['profile']['interests']),('career',agent['profile']['career_goals'])]:
                if c['topics'][0] in targets:
                    agent['beliefs'][c['id']][dim].update(value=.8,source='personal topic match',unknown=False)
        agent['group']='student group'
        agent['relationship_type']={a:'friend' if strength>.8 else 'classmate' if strength>.4 else 'weak contact'
                                    for a,strength in agent['contacts'].items()}
        agent['sharing_style']=traits.choices(['proactively shares','mainly with close friends','usually waits for questions','usually keeps information private'],weights=[3,48,13,10])[0]
        agent['source_trust']={source:traits.choices(range(1,6),weights=counts)[0] for source,counts in
                               {'older students':[1,2,11,50,10],'classmates':[1,4,29,35,5],'student group':[2,6,36,27,3]}.items()}
        agent['trait_origin']=dict(sharing_style='survey aggregate Q10, n=74',source_trust='survey aggregate Q8, n=74; independently sampled marginals')
    return courses,agents

def ranking(s,courses,minute):
    rows=[]
    available_hours=s.get('situation',{}).get('available_hours',s['free_hours'])
    for c in courses:
        cid=c['id']; beliefs=s['beliefs'][cid]
        values={k:b['value'] for k,b in beliefs.items()}
        terms={k:w*(1-values[k] if k=='workload' else values[k])/sum(s['weights'].values()) for k,w in s['weights'].items()}
        conditional=.05 if values['teaching']>.7 and values['workload']>.6 and available_hours>=8 else 0
        excluded=constraints(s['profile'],c)
        peers=[s['contacts'].get(a,0)*p['strength'] for a,p in s['known_intentions'].items()
               if p['course']==cid and minute-p['sent']<3*1440 and not excluded]
        peer=s['peer_weight']*max(peers,default=0)
        rows.append(dict(course=cid,name=c['name'],excluded=excluded,terms=terms,base=sum(terms.values()),
                         conditional=conditional,peer=peer,total=sum(terms.values())+conditional+peer))
    return sorted(rows,key=lambda r:(bool(r['excluded']),-r['total'],r['course']))


def practical_cohort(courses, agents, seed, *, individual_profiles=False):
    """Frozen synthetic scenario. Preference strata are design assumptions."""
    rng = random.Random(f'practical-cohort:{seed}')
    topic_led = set(rng.sample(sorted(agents), max(1, round(len(agents)*.2))))
    details = [
        ('Project and presentation', 'Individual or group project', 'End-of-term project', 'Milestone comments'),
        ('Three design exercises', 'Individual submissions', 'Staggered deadlines', 'Written exercise feedback'),
        ('Laboratory work and written exam', 'Individual exam', 'Weekly labs and final exam', 'Lab feedback'),
        ('Case report and short oral presentation', 'Individual presentation', 'Report and presentation near term end', 'Report feedback')]
    priorities = [('predictable grading and clear assessment requirements','grade'),
                  ('fitting coursework around limited available evenings','workload'),
                  ('avoiding dependence on group scheduling','team'),
                  ('receiving feedback before the next assessed task','teaching')]
    for course, values in zip(courses, details, strict=True):
        course['assessment_structure'] = dict(zip(('assessment','collaboration','timing','feedback'),values))
        course['description'] += ' ' + '. '.join(values) + '. Weekly hours and expected grades are unknown.'
    for aid, state in agents.items():
        state['topic_led'] = aid in topic_led
        if state['topic_led']:
            state['goal']='Study a subject closely matching my interest in '+state['profile']['interests'][0]
            dimension='interest'
        else:
            goal, dimension = rng.choice(priorities)
            state['goal']='All four subject areas are acceptable to me. My priority is '+goal+'.'
        if individual_profiles:
            individualize_profile(state, dimension, random.Random(f'personal-profile-v2:{seed}:{aid}'))
        elif not state['topic_led']:
            state['profile']['interests']=['broad computing electives']
            state['profile']['career_goals']=['general computing skills']
            state['weights'].update(interest=.25,career=.25)
            state['weights'][dimension]=1.6
            for beliefs in state['beliefs'].values():
                for dim in ('interest','career'):
                    beliefs[dim]=dict(value=.5,unknown=True,source='synthetic broad preference')


PROFILE_PRIORITIES = {'grade': 'grade_priority', 'workload': 'workload_sensitivity',
                      'interest': 'interest_priority', 'career': 'career_relevance_priority'}
PERSONAL_TRAITS = (*PROFILE_PRIORITIES.values(), 'grade_risk_sensitivity', 'self_efficacy',
                   'openness_to_evidence', 'peer_influence_sensitivity', 'decision_style')


def individualize_profile(state, dimension, rng):
    profile = state['profile']
    weights = state['weights']
    # Use the same personal priorities in the prompt and the observer's base score.
    for key in weights:
        weights[key] = round(rng.uniform(.15, .78), 2)
    weights[dimension] = round(rng.uniform(.80, .98), 2)
    for key, field in PROFILE_PRIORITIES.items():
        profile[field] = weights[key]
    for field in ('grade_risk_sensitivity', 'self_efficacy', 'openness_to_evidence'):
        profile[field] = round(rng.betavariate(2, 2), 2)
    profile['peer_influence_sensitivity'] = round(state['peer_weight'] / .15, 2)
    state['peer_weight'] = .15 * profile['peer_influence_sensitivity']
    profile['decision_style'] = rng.choice(('compares alternatives systematically', 'explores before narrowing down',
                                            'starts with a shortlist', 'decides once requirements are clear'))
    profile['major'] = rng.choice(('Computer Science', 'Software Engineering', 'Data Science',
                                   'Human-Computer Interaction'))
    profile['completed_courses'] = rng.sample(
        ('Introduction to Programming', 'Discrete Mathematics', 'Foundations of Design', 'Introductory Statistics'),
        k=rng.randint(1, profile['academic_stage']+1))
    profile['max_credits'] = rng.choice((20, 25, 30))
    state['origins']['personal_traits'] = 'Synthetic individual traits sampled by scenario seed and student ID'
