"""Regression checks against the frozen synthetic scenario and recorded evidence."""
from copy import deepcopy

from backend.interaction import natural, peer, student_view
from backend.interaction.population import population, ranking
from scripts.peer_report import report


def world():
    courses,agents=population(24,42)
    natural.initialize_profiles(agents,courses,42)
    peer.prepare(agents,courses,42)
    return courses,agents


def test_frozen_cards_background_and_old_intentions():
    courses,agents=world()
    assert (courses,agents)==world()
    orders=set()
    for actor,state in agents.items():
        view=student_view.build(actor,state,courses,0,'private_opening',None,False)
        order=tuple(c['id'] for c in view['courses'])
        orders.add(order)
        other=student_view.build(actor,state,courses,10,'opportunity',None,True)
        assert order==tuple(c['id'] for c in other['courses'])
        for key,item in view['state']['seen'].items():
            assert key in state['seen'] and item['read']<=0
        for contact,hint in view['state']['contact_background'].items():
            assert contact in state['contacts'] and 'text' not in hint
        assert all('text' not in c for c in view['courses'])
        assert 'ranking' not in view
        for contact in state['contacts']:
            agents[contact]['personal_leaning']='changed later in private'
        assert student_view.build(actor,state,courses,10,'opportunity',None,True)['state']['known_intentions']==other['state']['known_intentions']
    assert len(orders)>1


def test_double_claim_keeps_each_stance_and_an_unchanged_choice():
    state=dict(option_orders={'3':['none']},contacts={},personal_leaning='1',
               seen={'2':{'text':'The guidance helped me, but the report was heavy.'}})
    ctx=dict(student='S01',source='2')
    answer=dict(action='none',judgment_change='maintained',personal_leaning='1',peer_quote='The guidance helped me',
                assessment_reason='The guidance fits my experience. The workload may differ this year.',
                peer_assessment='partly_accept',claims=[
                    dict(quote='The guidance helped me',assessment='accept'),
                    dict(quote='the report was heavy',assessment='doubt')])
    peer.response_trace(ctx,answer,state,['S01','S02'],3)
    saved=state['last_peer_assessment']
    assert saved['claims']==answer['claims'] and saved['before']==saved['after']=='1'


def test_observer_score_sign_with_other_inputs_fixed():
    courses,agents=world()
    actor=deepcopy(agents['S01'])
    actor['free_hours']=3
    def score():
        return next(row for row in ranking(actor,courses,0) if row['course']=='1')['total']
    actor['beliefs']['1']['workload']['value']=.2
    less=score()
    actor['beliefs']['1']['workload']['value']=.9
    assert score()<less


def test_semantic_review_distinguishes_permission_from_support():
    from scripts.review_judgements import judgements
    text='The date and weekly hours have not been announced.'
    answer=dict(action='judge',course='1',source='handbook-1',quote=text,value=.5,
                dimension='workload',reason='The source does not provide weekly hours for Software Design.')
    data=dict(config={'run_id':'fixture'},events=[dict(id=7,actor='S01',kind='appraise',t=12)],
              calls=[dict(event=7,response=answer)],courses=[dict(id='1',name='Data Practice'),dict(id='2',name='Software Design')],
              snapshots=[dict(event=7,actor='S01',state={'seen':{'handbook-1':dict(text=text,read=11)}})])
    original=deepcopy(data)
    row,=judgements(data)
    assert row['flags']==['reason_names_a_different_course','official_workload_unknown']
    assert row['audit_status']=='requires_semantic_check' and data==original


def test_interview_wire_excludes_other_private_and_future_state(tmp_path,monkeypatch):
    import httpx
    import json
    import sys
    from scripts import inspect_snapshot

    courses,agents=world()
    state=agents['S01']
    state['private_opening']=dict(course='1',reason='My opening.',questions=[])
    future=deepcopy(state)
    future['private_opening']['reason']='FUTURE_CANARY'
    source=tmp_path/'fixture.json'
    source.write_text(json.dumps(dict(config=dict(protocol=peer.VERSION,run_id='fixture'),
        courses=courses,events=[dict(id=1),dict(id=2)],snapshots=[
            dict(actor='S01',event=1,t=0,state=state,ranking='OBSERVER_CANARY'),
            dict(actor='S02',event=1,t=0,state={'reason':'OTHER_CANARY'}),
            dict(actor='S01',event=2,t=40,state=future)])))
    output=tmp_path/'answer.json'
    def capture(url,*,json,**kwargs):
        assert 'CANARY' not in str(json) and 'My opening.' in str(json)
        return httpx.Response(200,request=httpx.Request('POST',url),json={'message':{'content':'{"explanation":"My opening.","quotes":[]}'}})
    monkeypatch.setattr(httpx,'post',capture)
    monkeypatch.setattr(sys,'argv',['interview',str(source),'S01','1','What are you considering?',str(output)])
    inspect_snapshot.main()
    assert json.loads(output.read_text())['citations_valid']
