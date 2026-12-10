import json
from collections import Counter
from pathlib import Path

import pytest
from backend.interaction import natural
from backend.interaction.analysis import audit
from backend.interaction.inference import action_schema
from backend.interaction.population import population,ranking
from backend.interaction.runtime import Run
from scripts.audit_sources import audit as audit_sources


def config(n=6):
    return dict(protocol=natural.VERSION,stage='pilot',seed=42,count=n,days=5,reminders=[2880,5760],budget=12,
                documents={'1':{'text':'There is a presentation.','available':1440}})


def simulate(path,policy,setup=None):
    r=Run(path);r.initialize(config())
    if setup:setup(r)
    def model(c):
        answer=policy(c)
        if c['trigger']!='deadline_final':answer.setdefault('concern','')
        if c['initial_act']:answer.update(initial_reason='My first option fits my current priorities.',
                                         explained_course=c['tentative_first'],largest_score_term='career')
        answer.setdefault('reason','I prefer to review at the deadline.')
        return answer,{'total_tokens':10},.1
    while r.step(model):pass
    data=r.export()
    assert audit(data)['validation']['passed']
    assert audit_sources(data)['passed']
    return data


def final(c):
    return {'action':'reserve'}


def test_contacts_marginals_and_private_scenario():
    counts=Counter()
    for seed in range(50):
        courses,agents=population(74,seed)
        natural.initialize_profiles(agents,courses,seed)
        for a,s in agents.items():
            counts[s['q9_band']]+=1
            assert len(s['contacts'])==s['target_contacts'] and a not in s['contacts']
            assert len(s['open_questions'])<=2 and s['question']
            assert set(s['known_intentions'])<=set(s['contacts'])
            assert all(v['origin']=='synthetic' and v['year'] for v in s['seen'].values())
            assert len(set(s['week_one_triggers']))==2
    for band,n in zip(natural.Q9,natural.Q9_COUNTS):
        key='10+' if band==natural.Q9[-1] else str(band)
        assert abs(counts[key]/3700-n/74)<.025


def test_delayed_handbook_and_single_appraisal_followup(tmp_path):
    times={}
    def policy(c):
        if c['trigger']=='deadline_final':return final(c)
        if c['initial_act']:
            times[c['student']]=1440+c['state']['check_delay']
            return {'action':'wait','wait_for':'handbook'}
        if c['time']==times[c['student']]:return {'action':'consult','course':'1'}
        if c['trigger']=='appraise':
            consult=[b['properties']['course']['enum'] for b in action_schema(c)['oneOf'] if b['properties']['action']['enum']==['consult']]
            assert all('1' not in ids for ids in consult)
            if c['student']=='S01' and not c['trigger_detail'].get('retry'):return {'action':'consult','course':'1'}
            return {'action':'wait','wait_for':'deadline_approaching','concern':'When is the presentation?'}
        return {'action':'wait','wait_for':'deadline_approaching'}
    data=simulate(tmp_path/'test',policy)
    assert len(set(times.values()))>1
    reads=[e for e in data['events'] if e['kind']=='document_read']
    assert len(reads)==6 and all(e['t']==times[e['actor']]+1 for e in reads)
    triggers=[e['payload']['trigger_id'] for e in data['events'] if 'trigger_id' in e['payload']]
    assert len(set(triggers))==len(triggers)==6
    assert audit(data)['retries']==1
    assert sum(e['kind']=='invalid_action' for e in data['events'])==1


def test_no_new_trigger_and_wait_clamping(tmp_path):
    def setup(r):
        for row in r.db.execute('select event,actor,state from snapshots').fetchall():
            s=json.loads(row['state'])
            for beliefs in s['beliefs'].values():
                for v in beliefs.values():v['unknown']=False
            r.db.execute('update snapshots set state=? where event=? and actor=?',(json.dumps(s),row['event'],row['actor']))
        r.db.commit()
    def policy(c):
        if c['trigger']=='deadline_final':return final(c)
        if c['initial_act']:return {'action':'wait','wait_for':'handbook'}
        if c['trigger']=='review_opportunity' and 'handbook-1' not in c['read_handbooks']:return {'action':'consult','course':'1'}
        return {'action':'wait','wait_until':9999999}
    d=simulate(tmp_path/'none',policy,setup)
    assert sum(e['kind']=='no_new_trigger' for e in d['events'])==6
    clipped=[e for e in d['events'] if e['kind']=='wait_clamped']
    assert all(e['payload']['scheduled']==7200 for e in clipped) and len(clipped)>=6
    assert natural.wait_time(dict(wait_until=-30,reason='later'),dict(time=300,calendar={'selection_deadline':700}),{'review_interval':120})==(-30,420)


def test_closing_including_failed_final_answers(tmp_path):
    def policy(c):
        if c['trigger']=='deadline_final':
            if c['student']=='S01':return {'action':'commit','course':c['tentative_first']}
            if c['student']=='S02':return {'action':'defer'}
            if c['student']=='S03':return {'action':'model_error','error':'truncated'}
            return final(c)
        return {'action':'wait','wait_until':7200}
    d=simulate(tmp_path/'close',policy)
    end={s['actor']:s['state'] for s in d['snapshots']}
    assert Counter(s['final_outcome'] for s in end.values())=={'submitted':1,'defer':1,'reserve':3,'asked_without_valid_record':1}
    assert all(s['deadline_top'] and s['final_asked'] for s in end.values())
    assert sum(e['kind']=='request_failed' for e in d['events'])==2


def test_deadline_reports_missing_opportunity(tmp_path):
    def setup(r):
        r.db.execute("delete from queue where kind='deadline_final' and actor='S01'")
        r.db.commit()
    def policy(c):
        return final(c) if c['trigger']=='deadline_final' else {'action':'wait','wait_until':7200}
    d=simulate(tmp_path/'lost',policy,setup)
    assert [s for s in d['snapshots'] if s['actor']=='S01'][-1]['state']['final_outcome']=='no_record_not_asked'


def test_same_seed_replay_resume_and_belief_signs(tmp_path):
    from copy import deepcopy
    from backend.interaction.runtime import encode
    from backend.interaction.analysis import audit
    curves=[]
    for interrupt in (False,True):
        path=tmp_path/str(interrupt)
        run=Run(path);run.initialize(config())
        def policy(c):
            a={'action':'reserve'} if c['trigger']=='deadline_final' else {'action':'wait','wait_until':7200}
            a.update(reason='Waiting.')
            if c['trigger']!='deadline_final':a['concern']=''
            if c['initial_act']:a.update(initial_reason='My current first option.',explained_course=c['tentative_first'],largest_score_term='career')
            return a,{},0
        for _ in range(12):assert run.step(policy)
        if interrupt:run.db.close();run=Run(path)
        while run.step(policy):pass
        data=run.export()
        assert audit(data)==audit(json.loads(encode(data)))
        curves.append(encode(data))
    assert curves[0]==curves[1]
    initial=data['snapshots'][0]
    s=deepcopy(initial['state']);cs=data['courses']
    s['profile']['unavailable_slots']=[]
    s['beliefs']['1']['teaching']['value']=0
    def utility():return next(r['base'] for r in ranking(s,cs,0) if r['course']=='1')
    s['beliefs']['1']['workload']['value']=.1
    low=utility();s['beliefs']['1']['workload']['value']=.8
    assert utility()<low


def test_q8_thresholds_and_firsthand_year():
    cs,agents=population(74,42);natural.initialize_profiles(agents,cs,42)
    a=next(s for s in agents.values() if any(e.get('source_type')=='firsthand' for e in s['seen'].values()))
    evidence=next(e for e in a['seen'].values() if e.get('source_type')=='firsthand')
    assert evidence['year']=='previous academic year'
    trust,threshold=natural.evidence_weight(a,evidence,'workload')
    assert trust==a['source_trust']['older students']/5
    a['threshold']+=.1
    assert natural.evidence_weight(a,evidence,'workload')[1]==pytest.approx(threshold+.1)
