"""Additional Section 15 checks for the historical and natural event contracts."""
from copy import deepcopy
import json
import pytest

from backend.interaction.analysis import audit
from backend.interaction.population import population,ranking
from backend.interaction.runtime import Run
from backend.interaction import natural


def test_multicast_is_one_message_three_independent_reads(tmp_path):
    run=Run(tmp_path/'queue')
    run.initialize(dict(count=4,days=8,stage='pilot',seed=3,budget=8))
    def act(c):
        s=c['state'];aid=c['student']
        if aid=='S01' and c['time']==1:
            choice=dict(action='send',channel='multicast',course='1',text='Last year my project was heavy.',
                        recipients=['S02','S03','S04'])
        elif s['inbox'] and c['time']<4000:
            choice=dict(action='plan',delay=1440*int(aid[-1]))
        elif s['inbox']:choice=dict(action='read',message=s['inbox'][0])
        else:choice=dict(action='wait')
        return choice,{},0
    while run.step(act):pass
    data=run.export()
    message=next(e for e in data['events'] if e['kind']=='sent')
    reads=[e for e in data['events'] if e['kind']=='read']
    assert len(reads)==3 and all(e['payload']['message']==message['id'] for e in reads)
    assert len({e['t'] for e in reads})>=2
    for e in reads:
        key=str(message['id'])
        earlier=[s for s in data['snapshots'] if s['actor']==e['actor'] and s['t']<e['t']]
        assert all(key not in s['state']['seen'] for s in earlier)
        seen=next(s['state']['seen'][key] for s in data['snapshots'] if s['event']==e['id'])
        assert 'audience' not in seen
    assert audit(data)['validation']['passed']


def test_frozen_peer_intent_multiple_copies_and_independent_base():
    cs,students=population(74,42)
    natural.initialize_profiles(students,cs,42)
    a=next(s for s in students.values() if s['known_intentions'])
    friend,intention=next(iter(a['known_intentions'].items()))
    original=deepcopy(intention);before=deepcopy(a['beliefs'])
    students[friend]['choice']='different future choice'
    assert a['known_intentions'][friend]==original
    # Three relay copies preserve the same root and cannot triple max peer utility.
    a['profile']['unavailable_slots']=[]
    intention.update(sent=0,strength=.7)
    first=ranking(a,cs,2)
    for i in range(3):a['seen'][str(100+i)]=dict(root='one-source',course=intention['course'])
    assert ranking(a,cs,2)==first
    a['known_intentions'].clear()
    off=ranking(a,cs,2)
    assert before==a['beliefs']
    assert {r['course']:r['base'] for r in first}=={r['course']:r['base'] for r in off}
    assert any(r['peer']>0 for r in first) and not any(r['peer'] for r in off)


def test_initial_score_conflict_is_flagged_and_kept(tmp_path):
    run=Run(tmp_path/'explain')
    run.initialize(dict(protocol=natural.VERSION,stage='pilot',count=6,seed=42,days=4,reminders=[],budget=3))
    def model(c):
        if c['trigger']=='deadline_final':return dict(action='defer',reason='I need more information.'),{},0
        top=c['ranking'][0]
        wrong=next(r for r in c['ranking'] if r['course']!=top['course'])
        return dict(action='wait',wait_until=5760,concern='',reason='Think later.',initial_reason='My claimed contribution is peer.',
                    explained_course=wrong['course'],largest_score_term='peer'),{},0
    while run.step(model):pass
    d=run.export()
    for state in (s['state'] for s in d['snapshots'] if 'initial_position' in s['state']):
        p=state['initial_position']
        assert p['conflict_with_score_terms'] and p['conflict_with_reported_course']
        assert p['reason']=='My claimed contribution is peer.'
    assert audit(d)['validation']['passed']
