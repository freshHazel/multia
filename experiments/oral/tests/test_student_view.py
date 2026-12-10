import json

import httpx
import pytest

from backend.interaction import inference, natural, peer, student_view, opportunities
from backend.interaction.population import population
from backend.interaction.request_audit import check_request, restricted_fields
from backend.interaction.interface import setup


@pytest.mark.parametrize('endpoint', ['http://127.0.0.1:11434/v1','http://localhost:8000/v1'])
@pytest.mark.parametrize('task,trigger', [
    ('initial_private_judgement','private_opening'), ('plan_or_act','opportunity'),
    ('commit','deadline_final'), ('appraise','appraise'), ('reply','reply_opportunity'),
    ('private_reconsideration','deadline_approaching'), ('encounter_response','encounter')])
def test_actual_request_is_blind(endpoint,task,trigger,monkeypatch):
    courses, agents=population(4,42)
    natural.initialize_profiles(agents,courses,42)
    peer.prepare(agents,courses,42)
    s=agents['S01']
    s.update(observer_rankings='CANARY',private_opening=dict(course='2', reason='My interest.',questions=[],observer_scores='CANARY'))
    s['profile']['observer_scores']='CANARY'
    s['seen']['12']=dict(text='Previous projects took me time.',course='1',read=1,unread_message_body='CANARY')
    s['questions']={'12':dict(read=1,status='pending')}
    view=student_view.build('S01',s,courses,2,trigger,'12',True)
    view.update(task=task,natural=True,peer_protocol=True,initial_act=False,
                minutes_remaining=100,private_opening=trigger=='private_opening',reply_sender='S02',present_contact='S02')
    setup(view,42)
    def capture(url,*,json,**kwargs):
        assert not check_request(json)
        assert 'CANARY' not in str(json)
        assert not restricted_fields(json)
        if url.endswith('/api/chat'):
            response={'message':{'content':'{}'},'prompt_eval_count':1,'eval_count':1}
        else:
            response={'choices':[{'message':{'content':'{}'}}]}
        return httpx.Response(200,request=httpx.Request('POST',url),json=response)
    monkeypatch.setenv('FMP_ENDPOINT',endpoint)
    monkeypatch.setattr(httpx,'post',capture)
    if trigger=='private_opening':
        view.pop('interface_v3')
        view.pop('peer_protocol')
    _,usage,_=inference.infer(view,'',dict(model='test',seed=42,protocol=peer.VERSION))
    assert usage['raw_output']=='{}' and usage['request_sha256']


def test_contact_schedule_nested_and_reproducible():
    agents={'S01':{'contacts':{'S02':.8},'contact_window':[540,840]},'S02':{'contacts':{'S01':.8},'contact_window':[600,1020]}}
    def events(level):
        return list(opportunities.encounters(agents,42,100,level))
    assert events('baseline')==events('baseline')
    assert set(events('low'))<set(events('baseline'))<set(events('high'))


def test_observer_leak_disqualifies_run(tmp_path):
    from backend.interaction.runtime import Run
    from backend.interaction.analysis import audit
    from backend.interaction.request_audit import ObserverLeak
    run=Run(tmp_path/'leak.sqlite')
    run.initialize(dict(protocol=peer.VERSION,stage='pilot',count=2,days=2,budget=1,seed=42,reminders=[]))
    def fail(_):
        raise ObserverLeak('restricted field')
    while run.step(fail):pass
    data=run.export()
    assert data['status']=='invalid_due_to_observer_leak' and audit(data)['invalid_due_to_observer_leak']
    assert not audit(data)['validation']['passed'] and not data['calls']


def test_no_encounters_outside_shared_hours():
    agents={'S01':{'contacts':{'S02':.8},'contact_window':[540,600]},
            'S02':{'contacts':{'S01':.8},'contact_window':[600,800]}}
    assert list(opportunities.encounters(agents,42,365,'high'))==[]


def test_handbook_appraisal_cannot_set_peer_utility():
    from backend.interaction.inference import action_schema
    courses,agents=population(4,43)
    natural.initialize_profiles(agents,courses,43)
    peer.prepare(agents,courses,43)
    s=agents['S01']
    s['seen']['handbook-1']=dict(course='1',text='A presentation is required.',read=4,sender='handbook')
    c=student_view.build('S01',s,courses,5,'appraise','handbook-1',True)
    c.update(task='appraise',natural=True,peer_protocol=True,minutes_remaining=600,initial_act=False)
    setup(c,42)
    fields=next(b['properties'] for b in action_schema(c)['oneOf'] if b['properties']['action']['enum']==['judge'])
    assert 'peer' not in fields['dimension']['enum']
    assert fields['peer_assessment']['enum']==['accept','partly_accept']
    assert fields['source']['enum']==['handbook-1']


def test_new_formal_cli_refuses_local_model_before_creating_file(tmp_path,monkeypatch):
    import sys
    from backend.interaction import __main__ as cli
    monkeypatch.delenv('SLURM_JOB_ID',raising=False)
    output=tmp_path/'local.sqlite'
    monkeypatch.setattr(sys,'argv',['process','network',str(output)])
    with pytest.raises(SystemExit):cli.main()
    assert not output.exists()
