import copy
import importlib.util
import json
from pathlib import Path
import pytest

from backend.peer_choice import appraisal_v2 as protocol
from backend.peer_choice.appraisal_analysis import analysis
from backend.peer_choice.engine import Study
from backend.peer_choice.materials import cohort
from backend.peer_choice.model import prepare, validate
from backend.peer_choice.report import audit_run
from test_peer_choice_v2 import answer, config

CFG=dict(config(),run_id='fixture-appraisal-v2',count=4,days=1,appraisal_protocol='v2',require_deadline_choice=True)


def request():
    cards,states=cohort(4,42)
    s=states['S01']
    s['seen']['doc']=dict(text='Feedback arrives weekly. Workload varies.',course='C02',read=900,
                           source_type='official',year='current',sender='handbook',root='doc')
    return s,prepare(cards,s,dict(actor='S01',t=901,kind='appraise',payload={'source':'doc'}),CFG)


def envelope(claims):
    return dict(claims=claims,leaning='',reason='More evidence needed.',questions=[])


def claim(stance='uncertain',action='small_update',**extra):
    c=dict(stance=stance,action=action,evidence_ids=['doc:2'],confidence=.5)
    if action!='maintain':c.update(dimension='workload',target_value=1)
    return dict(c,**extra)


@pytest.mark.parametrize(('stance','action'),[(s,a) for s,actions in protocol.RULES.items() for a in actions])
def test_allowed_combinations(stance,action):
    _,req=request()
    validate(req,envelope([claim(stance,action)]))


def test_mixed_batch_keeps_evidence_and_metadata_without_writing_failed_siblings():
    s,req=request()
    assert json.loads(req['messages'][1]['content'])['read_sentences']=={'doc:1':'Feedback arrives weekly.','doc:2':'Workload varies.'}
    r=envelope([claim(),claim('reject','update'),claim('not_applicable','maintain')])
    record=protocol.evaluate(req,r,1)
    assert [c['error_code'] for c in record['claims']]==[None,'STANCE_ACTION',None]
    old=s['beliefs']['C02']['workload']['value']
    protocol.apply(s,'doc',r,record,901,42)
    belief=s['beliefs']['C02']['workload']
    assert belief['value']==pytest.approx(min(1,old+.05))
    assert (belief['quote'],belief['confidence'],belief['evidence_ids'],belief['tentative'],belief['updated'])==('Workload varies.',.5,['doc:2'],True,901)
    assert [c['status'] for c in s['last_peer_assessment']['claims']]==['evaluated_updated','evaluated_unchanged']


def test_v2_scheduler_retry_replay_and_analysis(tmp_path):
    db=Study(tmp_path/'fixture.sqlite',CFG)
    db.initialize()
    def student(req):
        ctx=json.loads(req['messages'][1]['content'])
        if ctx['task']!='appraise':return answer(req)
        if not ctx.get('previous_response_error') or ctx['student']=='S01':
            return {'error':'broken JSON'},{},0
        assert ctx['previous_response_error']=='RESPONSE_FORMAT'
        ids=[next(iter(ctx['read_sentences']))]
        if 'workload' in ctx['update_dimensions']:
            good=claim(evidence_ids=ids)
        else:good=claim('reject','maintain',evidence_ids=ids)
        return envelope([good,claim('reject','update',evidence_ids=ids)]),{},0
    data=db.execute(student,2)
    assert data['status']=='complete' and audit_run(data)['validation']['passed']
    m=analysis(data)
    counts=m['counts']
    assert counts['retries']==counts['evaluations'] and counts['retries']>0
    assert counts['total_claims']==sum(counts['status'].values())
    assert counts['status']['failed'] and counts['attempts_without_observable_claims']
    assert set(a['attempt'] for a in m['attempts'])=={1,2}
    assert all(r['excluding_tentative']==r['initial'] for r in m['sensitivity'])
    assert m['review']['uncertain_small_update'] and not m['review']['accept']
    script=Path(__file__).resolve().parents[1]/'scripts/verify-peer-choice-3.py'
    spec=importlib.util.spec_from_file_location('replay_v2',script)
    replay=importlib.util.module_from_spec(spec);spec.loader.exec_module(replay)
    assert replay.verify(data)['fully_reproduced']
    broken=copy.deepcopy(data)
    call=next(c for c in broken['calls'] if c['usage'].get('appraisal_v2'))
    call['usage']['appraisal_v2']['attempt']=3
    assert not audit_run(broken)['validation']['passed']


def test_header_failure_preserves_independent_claim_and_existing_private_state():
    s,req=request()
    old_questions=list(s['open_questions'])
    response={'claims':[claim('reject','maintain')]}
    result=protocol.evaluate(req,response,1)
    assert not result['parsed'] and result['adopted'] and result['error_codes']==['RESPONSE_FORMAT']
    protocol.apply(s,'doc',response,result,901,42)
    assert s['open_questions']==old_questions
    assert s['last_peer_assessment']['claims'][0]['status']=='evaluated_unchanged'


def test_legacy_reparse_counts_only_material_actually_present():
    path=Path(__file__).resolve().parents[1]/'scripts/appraisal-v2-offline.py'
    spec=importlib.util.spec_from_file_location('offline_appraisal_test',path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    text="The tests aren't easy. Feedback arrives weekly."
    units=protocol.sentences('handbook-C02',text)
    assert mod.locate(text,'tests aren’t easy.  FEEDBACK arrives',units)==['handbook-C02:1','handbook-C02:2']
    assert mod.locate(text,'The tests are easy.',units)==[]
    assert mod.locate('It varies. It varies.','It varies.',protocol.sentences('doc','It varies. It varies.'))==[]
    assert mod.complete_prefix('{"claims":[{"assessment":"accept"},{"quote":"cut')==([{'assessment':'accept'}],True)


def test_claim_limit_and_finish_reason_preserved_on_truncation(monkeypatch):
    from backend.peer_choice.model import Transport
    _,req=request()
    assert req['schema']['properties']['claims']['maxItems']==3
    assert 'at most three' in req['messages'][0]['content']
    r=envelope([claim(),claim(),claim('reject','maintain',evidence_ids=['unread:1']),claim()])
    assert [c['error_code'] for c in protocol.evaluate(req,r,1)['claims']]==[None,None,'EVIDENCE_ID','CLAIM_LIMIT']
    class Reply:
        def raise_for_status(self): pass
        def json(self):
            return dict(choices=[dict(finish_reason='length',message=dict(content='{"claims":['))],usage=dict(total_tokens=4110))
    monkeypatch.setattr('backend.peer_choice.model.httpx.post',lambda *args,**kwargs:Reply())
    response,usage,_=Transport(dict(provider='vllm',endpoint='http://localhost:8080',model='test'))(req)
    assert 'error' in response and usage['finish_reason']=='length' and usage['request']['max_tokens']==4096


def test_native_thresholds_at_boundaries():
    from backend.peer_choice.native_smoke import thresholds
    assert all(thresholds(100, 100, 98, 100, 90, 0, 0).values())
    assert all(thresholds(5, 5, 5, 5, 4, 0, 0).values())
    assert not thresholds(72, 72, 72, 100, 79, 0, 0)['claim_pass_rate']
    assert not thresholds(100, 100, 98, 100, 90, 1, 0)['length_rate']
    assert thresholds(101, 101, 99, 100, 90, 1, 0)['length_rate']
    assert not any(thresholds(0, 0, 0, 0, 0, 0, 0).values())


@pytest.mark.parametrize('seed', [7, 11])
def test_native_observation_uses_exact_full_trajectory_prefix(tmp_path, seed):
    from backend.peer_choice.design import end_minute
    cfg = dict(CFG, count=5, days=5, seed=seed)

    def fixture(req):
        ctx = json.loads(req['messages'][1]['content'])
        if ctx['task'] == 'appraise':
            response = envelope([claim('reject', 'maintain', evidence_ids=[next(iter(ctx['read_sentences']))])])
            return response, dict(raw_output=json.dumps(response), finish_reason='stop'), 0
        return answer(req)

    def simulate(path, config):
        study = Study(path, config)
        try:
            study.initialize()
            return study.execute(fixture, 2)
        finally:
            study.db.close()

    smoke = simulate(tmp_path/'prefix', dict(cfg, smoke_observation_days=[2,3,4,5], smoke_response_target=1))
    full = simulate(tmp_path/'full', cfg)
    cutoff = end_minute(2)
    expected = [e for e in full['events'] if e['t'] <= cutoff]
    event_ids = {e['id'] for e in expected}
    assert smoke['status'] == 'smoke_sampled' and full['status'] == 'complete'
    assert smoke['events'] == expected
    assert smoke['calls'] == [c for c in full['calls'] if c['event'] in event_ids]
    assert smoke['snapshots'] == [s for s in full['snapshots'] if s['event'] in event_ids]
    assert audit_run(smoke)['validation']['passed']


def test_native_report_keeps_failed_attempts_visible(tmp_path):
    from backend.peer_choice.gates import REGISTRY
    from backend.peer_choice.native_smoke import assess
    cfg = dict(CFG, run_id='fixture-smoke-report', count=5, seed=7, days=5, provider='vllm',
               hardware_job_id='fixture', appraisal_code_commit='fixture', revision=REGISTRY['revision'],
               model=REGISTRY['model'], appraisal_max_tokens=4096, appraisal_max_claims=3,
               small_update_step=.05, smoke_observation_days=[2,3,4,5], smoke_response_target=100)

    def model(req):
        ctx = json.loads(req['messages'][1]['content'])
        if ctx['task'] != 'appraise':
            return answer(req)
        usage = dict(request=dict(messages=req['messages'], guided_json=req['schema'], max_tokens=4096))
        if not ctx.get('previous_response_error'):
            return {'error':'truncated'}, dict(usage,raw_output='{',finish_reason='length'), 0
        response = envelope([claim('reject','maintain', evidence_ids=[next(iter(ctx['read_sentences']))])])
        return response, dict(usage,raw_output=json.dumps(response),finish_reason='stop'), 0

    study = Study(tmp_path/'report.sqlite', cfg)
    study.initialize()
    data = study.execute(model, 1)
    study.db.close()
    data['analysis'] = audit_run(data)
    data['payload_sha256'] = 'fixture'
    results = assess(data)
    assert results['counts']['retries'] > 0 and not results['passed']
    assert results['length_rate'] == .5
    path = Path(__file__).resolve().parents[1]/'scripts/report-native-smoke.py'
    spec = importlib.util.spec_from_file_location('smoke_report',path)
    report = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(report)
    rendered = report.make_report(data)
    assert 'RESPONSE_FORMAT' in rendered and '50.00%' in rendered
    assert '含暂定更新' in rendered and 'S05' in rendered


def test_source_first_guidance_preserves_evidence_checks_and_stance_options():
    state, old = request()
    cards, _ = cohort(4, 42)
    event = dict(actor='S01', t=901, kind='appraise', payload={'source':'doc'})
    req = prepare(cards, state, event, dict(CFG, source_first_appraisal=True))
    assert req['schema'] == old['schema']
    assert req['messages'][1:] == old['messages'][1:]
    assert 'first identify the sentence' in req['messages'][0]['content']
    response = envelope([claim('reject','maintain',evidence_ids=[]), claim('reject','maintain')])
    assert [c['error_code'] for c in protocol.evaluate(req,response,1)['claims']] == ['EVIDENCE_ID',None]
