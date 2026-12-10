import copy
import json
from collections import Counter

import pytest

from backend.peer_choice.design import MARGINS, TRUST, apportion, end_minute
from backend.peer_choice.engine import Study, digest
from backend.peer_choice.gates import REGISTRY, mechanism
from backend.peer_choice.materials import cohort
from backend.peer_choice.model import prepare, validate
from backend.peer_choice.report import audit_run
from backend.interaction.natural import Q12
from test_peer_choice_v2 import answer, config


def test_frozen_population_and_field_margins():
    cards, states = cohort(30, 42)
    assert digest([cards,states]) == digest(cohort(30,42))
    assert [c['id'] for c in cards] == ['C01','C02','C03','C04']
    assert sum(s['topic_led'] for s in states.values()) == 6
    for field,weights in MARGINS.items():
        assert Counter(s[field] for s in states.values()) == Counter(apportion(weights,30))
    for source,weights in TRUST.items():
        assert Counter(s['source_trust'][source] for s in states.values()) == Counter(apportion(weights,30))
    assert Counter(x for s in states.values() for x in s['week_one_triggers']) == Counter(apportion(Q12,60))
    for actor,s in states.items():
        assert len(set(s['week_one_triggers'])) == 2
        assert actor not in s['contacts'] and s['target_contacts'] == len(s['contacts'])
        assert set(s['course_order']) == {c['id'] for c in cards}
        assert s['sleep']['wake'] <= s['contact_window'][0] < s['contact_window'][1] < s['sleep']['bed']
    assert len({tuple(s['course_order']) for s in states.values()}) > 1


def appraising(request):
    ctx=json.loads(request['messages'][1]['content'])
    if ctx['task']=='appraise':
        return dict(claims=[dict(assessment='doubt',quote=ctx['source']['text'],dimension='unchanged',
                     value=.5,applicability='I still need more information.')],
                    leaning=ctx['private_leaning'],reason='Retain my leaning.',questions=ctx['questions']),{},0
    if ctx['task']=='deadline_final':
        return {'action':'defer','reason':'I need more information.'},{},0
    return answer(request)


def test_receipted_chain_and_five_day_deadline(tmp_path):
    db=Study(tmp_path/'network',config())
    db.initialize()
    data=db.execute(appraising,3)
    assert data['status']=='complete' and audit_run(data)['validation']['passed']
    gate=mechanism(data)
    assert gate['passed'] and gate['conversations']>=1
    assert digest(gate)==digest(json.loads(json.dumps(gate)))
    assert data['events'][-1]['t']==end_minute(5)
    notices=[e for e in data['events'] if e['kind']=='notice_read']
    assert len(notices)==6 and len({e['t'] for e in notices})>1
    assert len([e for e in data['events'] if e['kind']=='deadline_reminder'])==12
    assert all(s['state']['final_outcome']=='deferred' and not s['state'].get('choice')
               for s in data['snapshots'] if s['event'] in {e['id'] for e in data['events'] if e['kind']=='deadline_final'})
    initial={s['actor']:s['state'] for s in data['snapshots'] if s['event']==1}
    for call in data['calls']:
        ctx=json.loads(call['usage']['request_context']['messages'][1]['content'])
        if 'courses' in ctx:
            assert [c['id'] for c in ctx['courses']]==initial[ctx['student']]['course_order']
        if not ctx['handbook_notice']:
            assert 'consult' not in [m['action'] for m in ctx.get('menu',[])]
    altered=copy.deepcopy(data)
    altered['events']=[e for e in altered['events'] if e['kind']!='read']
    assert not mechanism(altered)['passed']


def test_mixed_claims_quote_attribution_and_relative_wait():
    cards,states=cohort(6,42)
    s=states['S01']
    s['seen']['example']=dict(course='C02',source_type='firsthand',year='previous',sender='S02',
                               text='The feedback was helpful. The workload was heavy.')
    event=dict(t=780,actor='S01',kind='appraise',id=101,payload={'source':'example'})
    req=prepare(cards,s,event,config())
    decision=dict(claims=[
        dict(quote='The feedback was helpful.',assessment='accept',dimension='teaching',value=.75,applicability='Useful feedback.'),
        dict(quote='The workload was heavy.',assessment='doubt',dimension='unchanged',value=.5,applicability='Different timetable.')],
        leaning='',reason='My timetable is different.',questions=[])
    validate(req,decision)
    decision['claims'][0]['quote']=cards[1]['description']
    with pytest.raises(ValueError,match='quote absent'):validate(req,decision)
    req=prepare(cards,s,dict(event,kind='opportunity',payload={}),config())
    validate(req,dict(action='wait',wait_hours=3,reason='I have time later.'))
    for value in (True,-1,0,121,2.5):
        with pytest.raises(ValueError):validate(req,dict(action='wait',wait_hours=value,reason='Later.'))


def test_formal_checkpoint_stops_without_valid_chains(tmp_path):
    cfg=dict(config('network'),count=30)
    study=Study(tmp_path/'checkpoint',cfg);study.initialize()
    def silent(req):
        ctx=json.loads(req['messages'][1]['content'])
        if ctx['task'] in ('encounter','opportunity','inbox_window'):return {'action':'none'},{},0
        return answer(req)
    partial=study.execute(silent,3)
    assert partial['status']=='BLOCKED_MECHANISM'
    assert partial['events'][-1]['t']==REGISTRY['chain']['checkpoint_minute']
    assert not any(e['kind']=='deadline_final' for e in partial['events'])
    assert study.execute(silent,3)==partial


def test_failed_opening_blocks_all_subsequent_social_traffic(tmp_path):
    study=Study(tmp_path/'invalid-opening',config())
    study.initialize()
    data=study.execute(lambda req: ({'error':'invalid structure'},{},0),2)
    assert data['status']=='INCOMPLETE_OPENING'
    assert len(data['calls'])==12
    assert not {'sent','encounter','document_read'} & {e['kind'] for e in data['events']}


def test_requested_review_is_private_and_has_no_fabricated_peer_source(tmp_path):
    cfg=dict(config(),scheduled_private_review=True)
    study=Study(tmp_path/'review',cfg);study.initialize()
    def decide(req):
        ctx=json.loads(req['messages'][1]['content'])
        if ctx['task']=='opportunity':
            return {'action':'wait','wait_hours':1,'reason':'I want to revisit this.'},{},0
        if ctx['task']=='private_reconsideration':
            return dict(leaning='',reason='I am still weighing my time.',questions=[],confidence='uncertain'),{},0
        if ctx['task'] in ('encounter','inbox_window','reply_opportunity'):
            return {'action':'none'},{},0
        return appraising(req)
    data=study.execute(decide,2)
    reviews=[s for s in data['snapshots'] if s['state'].get('private_review',{}).get('event')==s['event']]
    assert reviews and all(s['state']['private_review']['origin']=='self_reflection' for s in reviews)
    assert all(s['state']['personal_leaning']=='' for s in reviews)
    assert not mechanism(data)['passed']


def test_redundant_read_requests_keep_only_one_receipt(tmp_path):
    study = Study(tmp_path/'double-read.sqlite', config())
    study.initialize()
    actor = 'S02'
    state = study.state(actor)
    with study.db:
        study.message('S01',700,actor,'How is Data Practice?',1,'direct',study.state('S01'))
        mid = study.db.execute("select id from queue where kind='sent'").fetchone()[0]
        delivery = study.db.execute("select id from queue where kind='delivered' and parent=?",(mid,)).fetchone()[0]
        def apply(eid):
            e = dict(study.db.execute('select * from queue where id=?',(eid,)).fetchone())
            e['payload'] = json.loads(e['payload'])
            study.apply(e,state,None)
        apply(delivery)
        for _ in range(2):
            apply(study.add(702,'read',actor,dict(message=mid),delivery))
        kinds = [k for k, in study.db.execute('select kind from queue where parent=? order by id',(delivery,))]
        assert kinds == ['read','already_read']
        assert study.db.execute("select count(*) from queue where kind='reply_opportunity'").fetchone()[0] == 1
        assert study.db.execute("select count(*) from queue where kind='appraise'").fetchone()[0] == 1


@pytest.mark.parametrize('fail_deadline', [False, True])
def test_mandatory_deadline_preserves_early_choice_and_requires_one_submission(tmp_path, fail_deadline):
    study = Study(tmp_path/'mandatory', dict(config(), require_deadline_choice=True))
    study.initialize()
    deadlines = Counter()

    def student(req):
        ctx = json.loads(req['messages'][1]['content'])
        actor, task = ctx['student'], ctx['task']
        submit = dict(action='submit', course=ctx['eligible'][0], reason='Fits my timetable.')
        if task == 'opportunity':
            return (submit if actor == 'S01' else dict(action='hold')), {}, 0
        if task == 'inbox_window' and ctx.get('submitted_course'):
            with pytest.raises(ValueError):
                validate(req, submit)
        if task == 'deadline_final':
            deadlines[actor] += 1
            assert [m['action'] for m in ctx['menu']] == ['submit']
            for invalid in ('hold', 'defer', 'none', 'wait'):
                with pytest.raises(ValueError):
                    validate(req, dict(action=invalid))
            for invalid in ('C99', ctx['eligible'][:2]):
                with pytest.raises(ValueError):
                    validate(req, dict(submit, course=invalid))
            if actor == 'S02' and (fail_deadline or deadlines[actor] == 1):
                return dict(action='hold'), {}, 0
            return submit, {}, 0
        return appraising(req)

    data = study.execute(student, 2)
    assert deadlines == Counter(S02=2, S03=1, S04=1, S05=1, S06=1)
    assert data['status'] == ('incomplete' if fail_deadline else 'complete')
    assert study.state('S02')['final_outcome'] == ('model_failed' if fail_deadline else 'submitted')
    errors = audit_run(data)['validation']['errors']
    assert errors == ([['required_deadline_submission', 'S02']] if fail_deadline else [])
