import copy
import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor

import pytest

from backend.peer_choice import VERSION
from backend.peer_choice.__main__ import location, load
from backend.peer_choice.engine import Study,CAP,awake
from backend.peer_choice.report import audit_run, inspect_run


def config(stage='pilot'):
    return dict(protocol=VERSION,seed=42,days=5,count=6,budget=8,stage=stage)


def answer(req):
    ctx=json.loads(req['messages'][1]['content'])
    task=ctx['task'];first,second=ctx['eligible'][:2]
    if task=='private_opening':
        r=dict(course=first,alternative=second,reason='My schedule.',tradeoff='Time.',confidence='tentative',questions=['What is the workload?'])
    elif task=='appraise':
        r=dict(incorrect='exercise failure path')
    elif task=='appraisal_fallback':
        r=dict(reason='The real workload is unknown.')
    elif task in ('reply_opportunity','encounter'):
        r=dict(action='send',to=ctx.get('present_contact') or ctx['reply_to_sender'],text='What is the Software Design workload?')
    elif task=='deadline_final':
        r=dict(action='submit',course=first,reason='Fits my schedule.')
    elif task=='inbox_window':
        r=dict(action='read',message=ctx['inbox'][0]['id'])
    elif 'consult' in [e['action'] for e in ctx['menu']]:
        schema=next(b for b in req['schema']['oneOf'] if b['properties']['action']['enum']==['consult'])
        r=dict(action='consult',course=schema['properties']['course']['enum'][0])
    else:r=dict(action='none')
    return r,{},0


def simulate(tmp_path,workers=1):
    run=Study(tmp_path,config());run.initialize()
    return run,run.execute(answer,workers)


def test_encounters_are_delivered_read_and_answerable_despite_failure(tmp_path):
    run,d=simulate(tmp_path/'one')
    result=inspect_run(d)
    for case in result['cases'][:5]:
        assert case['outcome']=='send'
        assert len(case['turns'])==CAP
        for turn in case['turns']:
            assert turn['sent_at']==turn['delivered_at']<=turn['read_at']
            assert {turn['from_student'],turn['to']}=={case['actor'],case['partner']}
            assert bool(turn['reply_opportunity'])!=turn['cap_reached']
    assert len(result['cases'])>=3
    assert audit_run(d)['validation']['passed']
    assert sum(e['kind']=='appraisal_fallback' for e in d['events'])>0
    assert len({(e['actor'],e['payload']['source']) for e in d['events'] if e['kind']=='appraise' and e['payload']['source'].startswith('handbook')})==sum(e['kind']=='document_read' for e in d['events'])
    assert run.execute(answer,2)['events']==d['events']


def test_inputs_do_not_expose_unread_body_or_ranking(tmp_path):
    _,d=simulate(tmp_path/'one',3)
    calls=[json.loads(c['usage']['request_context']['messages'][1]['content']) for c in d['calls']]
    preview=next(c for c in calls if c.get('inbox') and c['task']=='inbox_window')['inbox'][0]
    assert set(preview)=={'id','sender','channel','is_question'}
    assert all('ranking' not in c for c in calls)
    assert all(c['source_id'] in next(x['visible'] for x in d['calls'] if json.loads(x['usage']['request_context']['messages'][1]['content'])==c) for c in calls if c['task']=='appraise')
    corrupted=copy.deepcopy(d);corrupted['snapshots'][0]['ranking'][0]['total']+=1
    assert not audit_run(corrupted)['validation']['passed']


def test_parallel_order_and_sleep(tmp_path):
    _,one=simulate(tmp_path/'serial')
    _,many=simulate(tmp_path/'parallel',3)
    assert one['events']==many['events'] and one['snapshots']==many['snapshots'] and one['calls']==many['calls']
    initial={s['actor']:s['state'] for s in one['snapshots'] if s['event']==1}
    for e in many['events']:
        if e['actor'] and e['kind'] not in ('delivered','sent'):assert awake(initial[e['actor']],e['t'])
    r=Study(tmp_path/'night',config());r.initialize()
    with r.db:r.add(180,'opportunity','S01')
    with ThreadPoolExecutor(max_workers=1) as pool:r.step_batch(answer,pool)
    assert not r.db.execute('select 1 from calls').fetchone()
    assert r.db.execute("select min(t) from queue where parent is not null and kind='opportunity' and actor='S01' and t<540").fetchone()[0]==initial['S01']['sleep']['wake']


def test_reject_old_config_database_output(tmp_path,monkeypatch):
    with pytest.raises(ValueError):Study(tmp_path/'x',dict(config(),protocol='fmp-peer-choice-1'))
    con=sqlite3.connect(tmp_path/'old.sqlite');con.execute('create table run(config text)');con.execute('insert into run values(?)',(json.dumps({'protocol':'fmp-time-1'}),));con.commit();con.close()
    with pytest.raises(ValueError):Study(tmp_path/'old.sqlite',config())
    monkeypatch.chdir(tmp_path)
    folder=location('old');folder.mkdir(parents=True)
    (folder/'run.json').write_text(json.dumps({'config':{'protocol':'fmp-peer-choice-1'}}))
    with pytest.raises(ValueError):load('old')
    with pytest.raises(ValueError):location('../time/old')


def test_isolation_reuses_openings_without_peer_traffic(tmp_path):
    _,natural=simulate(tmp_path/'network')
    frozen={s['actor']:s['state'] for s in natural['snapshots'] if s['state'].get('private_opening',{}).get('event')==s['event']}
    r=Study(tmp_path/'isolated',config('isolation'));r.initialize(frozen)
    d=r.execute(answer,1)
    assert not any(e['kind'] in ('sent','encounter','group_background','private_opening') for e in d['events'])
    assert {s['actor']:s['state'] for s in d['snapshots'] if s['event']==1}==frozen


def test_missing_reply_is_separate_from_declining_to_speak(tmp_path):
    run=Study(tmp_path/'silence',config());run.initialize()
    def silent(req):
        ctx=json.loads(req['messages'][1]['content'])
        if ctx['task']=='encounter' and ctx['student']=='S04':return {'action':'none'},{},0
        if ctx['task']=='reply_opportunity':return {'action':'none','reason':'No first-hand experience.'},{},0
        return answer(req)
    d=run.execute(silent,2)
    info=inspect_run(d)
    assert not info['errors']
    case=next(c for c in info['cases'] if c['outcome']=='none')
    assert case['reason']=='沉默动机未知' and not case['turns']
    row=next(m for m in info['messages'] if m['reply_action']=='none')
    d['events']=[e for e in d['events'] if e['id']!=row['reply_opportunity']]
    d['calls']=[c for c in d['calls'] if c['event']!=row['reply_opportunity']]
    assert ['reply_opportunity',row['message'],row['to']] in inspect_run(d)['errors']


def test_group_background_and_menu_are_visible_without_unread_content(tmp_path):
    _,d=simulate(tmp_path/'group')
    contexts=[json.loads(c['usage']['request_context']['messages'][1]['content']) for c in d['calls']]
    social=[c for c in contexts if c['task']=='opportunity' and any(x['action']=='send' for x in c['menu'])]
    assert len({tuple(x['action'] for x in c['menu']) for c in social})>1
    assert all(c['handbook_directory']['unknown'] for c in social[0]['courses'])
    msg=next(e for e in d['events'] if e['kind']=='sent' and e['payload']['origin']=='synthetic')
    early=next(c for c in contexts if c.get('inbox') and c['task']=='inbox_window' and
               any(x['id']==str(msg['id']) for x in c['inbox']))
    assert msg['payload']['text'] not in json.dumps(early)
    assert early['inbox'][0]['is_question'] is True
    sent=next(c for c in d['calls'] if json.loads(c['usage']['request_context']['messages'][1]['content'])['task']=='encounter')['usage']['request_context']
    branch=next(b for b in sent['schema']['oneOf'] if b['properties']['action']['enum']==['send'])
    assert branch['required']==['action','to','text']
