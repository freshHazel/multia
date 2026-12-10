import math
from typing import Protocol

FIELDS=['interest_fit','career_value_belief','expected_workload','perceived_difficulty','expected_grade_attractiveness','confidence_in_success','information_confidence','social_support']

def initial_beliefs(agent,courses):
    p=agent['profile']
    return {c['id']:dict(zip(FIELDS,[len(set(p['interests'])&set(c['topics']))/max(1,len(p['interests'])),len(set(p['career_goals'])&set(c['careers']))/max(1,len(p['career_goals'])),c['workload'] if c['workload'] is not None else .5,.5,.5,p['self_efficacy'],.3,.5])) for c in courses}

def constraints(profile,course):
    reasons=[]
    if profile.get('exclude_completed_electives') and course['id'] in profile['completed_courses']:
        reasons.append('already_completed')
    if profile['academic_stage'] not in course['stages']: reasons.append('academic_stage')
    if set(course['prerequisites'])-set(profile['completed_courses']): reasons.append('prerequisites')
    if set(course['slots'])&set(profile['unavailable_slots']): reasons.append('timetable')
    if course['credits']>profile['max_credits']: reasons.append('credits')
    return reasons

class DecisionModel(Protocol):
    def decide(self,agent,courses,beliefs,config,rng): ...

class UtilityBasedDecisionModel:
    def decide(self,agent,courses,beliefs,config,rng):
        p=agent['profile']; w={'interest':p['interest_priority'],'career':p['career_relevance_priority'],'grade':p['grade_priority'],'workload':p['workload_sensitivity'],'risk':p['grade_risk_sensitivity']*(1-p['risk_tolerance']),'social':p['peer_influence_sensitivity']}
        w.update(config['weights']); candidates=[]
        for c in courses:
            b=beliefs[c['id']]; excluded=constraints(p,c)
            terms={'interest':w['interest']*b['interest_fit'],'career':w['career']*b['career_value_belief'],'grade':w['grade']*b['expected_grade_attractiveness'],'workload':-w['workload']*b['expected_workload'],'risk':-w['risk']*b['perceived_difficulty']*(1-b['confidence_in_success']),'social':w['social']*b['social_support']}
            terms={'interest':b['interest_fit']} if config['decision_model']=='baseline' else terms
            u=sum(terms.values())
            candidates.append({'course_id':c['id'],'utility':None if excluded else u,'probability':0.,'excluded':excluded,'terms':terms,'input':b.copy()})
        valid=[c for c in candidates if c['utility'] is not None]
        if valid:
            top=max(c['utility'] for c in valid); vals=[math.exp((c['utility']-top)/config['temperature']) for c in valid]
            for c,v in zip(valid,vals): c['probability']=v/sum(vals)
            chosen=rng.choices(valid,weights=vals)[0] if config['sample_choice'] else max(valid,key=lambda c:c['utility'])
            choice=chosen['course_id']
        else: choice=None
        factors = [{'course_id':c['course_id'], 'terms':c['terms'].copy(), 'utility':c['utility'], 'excluded':c['excluded'][:]} for c in candidates]
        return {'reason_factors':factors,'choice':choice,'weights':w,'temperature':config['temperature'],'candidates':candidates,'reason':f"{config['decision_model']}: choice={choice}; see candidate terms and constraints"}

class CalibratedUtilityModel(UtilityBasedDecisionModel):
    pass

class LearnedDecisionModel:
    def decide(self,*args):
        raise ValueError('Learned model disabled: requires participant-level validation and adequate independent samples')
