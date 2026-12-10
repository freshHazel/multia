"""Offline paired runs through the same CLI and replay exporter used by a model run."""
import json
import sys
import pytest
from backend.interaction import __main__ as cli, peer
from backend.interaction.inference import action_schema
from scripts.peer_report import report
from scripts.compare_pair import compare,initial
from scripts.audit_sources import audit


def test_blind_opening_and_paired_exchange(tmp_path,monkeypatch):
    private_calls=[];sender=None;recipient=None;sent=False;offered=[]
    def model(ctx,prompt,cfg):
        nonlocal sender,recipient,sent
        aid=ctx['student'];s=ctx['state']
        if ctx.get('private_opening'):
            assert cfg['stage']=='pilot' and 'ranking' not in ctx and 'beliefs' not in s
            assert 'explained_course' not in str(action_schema(ctx))
            assert ctx['eligible']==[c['id'] for c in ctx['courses'] if c['id'] in ctx['eligible']]
            if sender is None and s['contacts']:
                sender=aid;recipient=next(iter(sorted(s['contacts'])))
            private_calls.append(aid)
            return dict(course='' if aid=='S06' else ctx['eligible'][-1],
                        reason=f'private motivation of {aid}',questions=[]),{},0
        options={b['properties']['action']['enum'][0] for b in action_schema(ctx)['oneOf']}
        assert ctx['handbooks_available'] and ctx['calendar']['handbook_release']==0
        assert 'private motivation of '+aid==s['private_opening']['reason']
        assert 'official_notice' not in ctx
        if cfg['stage']=='isolation':assert 'send' not in options
        if ctx['trigger']=='deadline_final':return dict(action='reserve',reason='Still undecided.'),{},0
        a=dict(action='none',reason='I have no next step.')
        if 'send' in options:
            offered.append(aid)
            if aid==sender and not sent:
                sent=True
                a=dict(action='send',text='Practice matters to me.',speech='statement',channel='direct',
                       course=ctx['eligible'][0],recipients=[recipient],shares='reason',concern='',reason='A relevant consideration.')
        if aid==recipient and s['inbox']:
            a=dict(action='read',message=s['inbox'][0],reason='Read the note.',concern='')
        if ctx['trigger']=='appraise':
            a.update(peer_assessment='accept',peer_quote='Practice matters',assessment_reason='Relevant even with limited time.',
                     judgment_change='changed',personal_leaning=s['personal_leaning'])
        return a,{},0
    monkeypatch.setattr(cli,'infer',model)
    def launch(stage,args):
        path=tmp_path/(stage+'.sqlite')
        monkeypatch.setattr(sys,'argv',['run',stage,str(path),*args])
        cli.main()
        return json.loads(path.with_suffix('.json').read_text())
    net=launch('pilot',['--count','6'])
    iso=launch('isolation',['--baseline',str(tmp_path/'pilot.json')])
    assert len(private_calls)==6 and net['config']['protocol']==peer.VERSION
    assert initial(net)==initial(iso)
    assert audit(net)['passed'] and audit(iso)['passed']
    assert compare(net,iso)['network']['messages']==1
    summary=report(net)
    assert summary['sent']==summary['deliveries']==summary['reads']==1
    assert summary['readers_with_evaluation']==1
    assert summary['chains'][0]['recipient']==recipient
    assert summary['chains'][0]['opening']['reason'] not in summary['chains'][0]['text']
    assert summary['private_positions']['S06']['course']==''
    assert any(t['trace'] and t['trace']['non_send_reason'] is None for t in summary['opportunities'])
    assert report(iso)['evaluation_rate'] is None
    assert any(s['state']['private_opening']['course']!=s['ranking'][0]['course'] for s in net['snapshots']
               if s['state'].get('private_opening',{}).get('course'))
    for s in net['snapshots']:
        if s['actor']!=recipient:assert not any(x.isdigit() for x in s['state']['seen'])


def test_private_opening_reaches_ollama_without_action_trigger(monkeypatch):
    from backend.interaction import inference
    import httpx

    def capture(url, *, json, **kwargs):
        assert json['messages'][0]['content'] == peer.OPENING_PROMPT
        assert 'ranking' not in json['messages'][1]['content']
        assert json['format']['properties']['course']['enum'] == ['', '1']
        return httpx.Response(200, request=httpx.Request('POST', url), json={
            'message': {'content': '{"course":"","reason":"Still considering.","questions":[]}'},
            'prompt_eval_count': 50, 'eval_count': 10, 'done_reason': 'stop',
        })

    monkeypatch.setenv('FMP_ENDPOINT', 'http://127.0.0.1:11434/v1')
    monkeypatch.setattr(inference.httpx, 'post', capture)
    answer, _, _ = inference.infer({'private_opening': True, 'eligible': ['1']}, '',
                                   {'model': 'qwen3:8b', 'seed': 42})
    assert answer['course'] == ''


@pytest.mark.parametrize('arm', ['no_exposure','choice_only','choice_plus_reason','neutral_message'])
def test_controlled_arms_start_at_same_opening(tmp_path, monkeypatch, arm):
    def model(ctx,prompt,cfg):
        if ctx.get('private_opening'):
            assert cfg['stage']=='pilot'
            return dict(course='',questions=['My own question?'],reason='Still considering.'),{},0
        if ctx['task']=='commit':return dict(action='undecided',reason='Still considering.'),{},0
        if ctx['trigger']=='exposure_review':
            evidence=[e for e in ctx['state']['seen'].values() if e.get('sender')=='S01' and e.get('read',-1)>=0]
            assert bool(evidence)==(arm!='no_exposure')
            return dict(action='reflect',course='',reason='I am still considering.'),{},0
        return dict(action='none',reason='No action now.'),{},0
    monkeypatch.setattr(cli,'infer',model)
    def launch(stage,*args):
        path=tmp_path/(stage+'.sqlite')
        monkeypatch.setattr(sys,'argv',['process',stage,str(path),'--days','2',*args])
        cli.main()
        return json.loads(path.with_suffix('.json').read_text())
    pilot=launch('pilot','--count','2')
    branch=launch('exposure','--baseline',str(tmp_path/'pilot.json'),'--exposure-arm',arm)
    assert initial(branch)==initial(pilot)
    assert sum(e['kind']=='sent' for e in branch['events'])==(arm!='no_exposure')
    assert branch['analysis']['failures']==0 and audit(branch)['passed']
    assert all(c['response']['reason'] for c in branch['calls'])
    assert all('My own question?' in s['open_questions'] for s in initial(branch).values())


@pytest.mark.parametrize('turn_limit',[2,6])
def test_read_question_reply_and_exact_claim_chain(tmp_path,monkeypatch,turn_limit):
    participants={}
    def model(ctx,prompt,cfg):
        state=ctx['state']
        if ctx.get('private_opening'):
            if not participants and state['contacts']:
                participants.update(sender=ctx['student'],reader=next(iter(state['contacts'])))
            return dict(course=ctx['eligible'][0],reason='My personal goal.',questions=[]),{},0
        actor=ctx['student']
        if ctx['task']=='commit':return dict(action='commit',course=ctx['eligible'][-1],reason='My final judgement.'),{},0
        if ctx['task']=='appraise':
            source=state['seen'][ctx['source']]
            return dict(action='none',reason='Consider the actual words.',peer_quote=source['text'],peer_assessment='question',
                        judgment_change='maintained',assessment_reason='I still need current information.',
                        personal_leaning=state['personal_leaning']),{},0
        if ctx['task']=='reply':
            return dict(action='send',course='1',channel='direct',recipients=[ctx['reply_sender']],speech='reply',
                        reply_to=ctx['source'],outcome='unknown',text='I do not know the current hours.',shares='neither',
                        reason='Answer the question.',concern=''),{},0
        if ctx['task'] in ('plan_or_act','check_inbox') and state['inbox']:
            return dict(action='read',message=state['inbox'][0],concern='',reason='Check my inbox.'),{},0
        if ctx['task']=='plan_or_act' and actor==participants['sender'] and not state['sent']:
            return dict(action='send',course='1',channel='direct',recipients=[participants['reader']],speech='question',
                        text='Do you know the weekly project hours?',shares='neither',reason='Ask a contact.',concern=''),{},0
        return dict(action='none',reason='No further action.'),{},0
    monkeypatch.setattr(cli,'infer',model)
    p=tmp_path/'chain.sqlite'
    monkeypatch.setattr(sys,'argv',['process','pilot',str(p),'--count','4','--days','14','--max-utterances',str(turn_limit)])
    cli.main()
    d=json.loads(p.with_suffix('.json').read_text())
    assert audit(d)['passed']
    assert d['analysis']['failures']==0
    sends=[e for e in d['events'] if e['kind']=='sent']
    assert len(sends)==turn_limit
    assert [e['payload']['turn'] for e in sends]==list(range(1,turn_limit+1))
    for previous,current in zip(sends,sends[1:]):
        assert current['payload']['reply_to']==str(previous['id'])
        assert current['payload']['conversation']==sends[0]['id']
    assert sends[-1]['payload']['termination']=='turn_cap'
    assert len(report(d)['chains'])==turn_limit


def test_formal_size_paired_cli_replay_and_suppressed_encounters(tmp_path,monkeypatch):
    from backend.interaction import verify
    monkeypatch.setenv('SLURM_JOB_ID','mock')
    monkeypatch.setenv('FMP_MODEL','Qwen3-14B-AWQ')
    monkeypatch.setenv('FMP_MODEL_REVISION','mock-fixture-only')
    def model(c,prompt,cfg):
        if c.get('private_opening'):
            return dict(course=c['eligible'][-1],reason='Independent choice.',questions=[]),{},0
        if c['task']=='commit':return dict(action='undecided',reason='No decision yet.'),{},0
        return dict(action='none',reason='No action now.'),{},0
    monkeypatch.setattr(cli,'infer',model)
    def launch(stage,*args):
        p=tmp_path/(stage+'.sqlite')
        monkeypatch.setattr(sys,'argv',['process',stage,str(p),*args])
        cli.main()
        verify.verify(p.with_suffix('.json'))
        return json.loads(p.with_suffix('.json').read_text())
    natural=launch('network','--count','20')
    isolated=launch('isolation','--baseline',str(tmp_path/'network.json'))
    assert natural['config']['days']==14 and natural['t0_snapshot_sha256']==isolated['t0_snapshot_sha256']
    assert compare(natural,isolated)['network']['messages']==0
    def contacts(run,kind):
        return [(e['t'],e['actor'],e['payload']['partner']) for e in run['events'] if e['kind']==kind]
    assert contacts(natural,'encounter')==contacts(isolated,'suppressed_by_condition')
    assert contacts(natural,'encounter') and audit(isolated)['passed']
    original=(tmp_path/'network.json').read_bytes()
    monkeypatch.setattr(sys,'argv',['process','replay',str(tmp_path/'network.sqlite')])
    cli.main()
    assert (tmp_path/'network.json').read_bytes()==original


def test_non_course_encounter_records_words_without_course_evidence(tmp_path):
    from backend.interaction.runtime import Run
    run=Run(tmp_path/'other.sqlite')
    run.initialize(dict(run_id='non-course',protocol=peer.VERSION,stage='pilot',count=4,seed=42,days=14,budget=10,reminders=[]))
    def model(ctx):
        if ctx.get('private_opening'):answer=dict(course='',reason='Uncertain.',questions=[])
        elif ctx['task']=='encounter_response':answer=dict(action='other_topic',reason='Discuss the weekend.',text='I went swimming.')
        elif ctx['task']=='commit':answer=dict(action='reserve',reason='I will keep considering.')
        else:answer=dict(action='none',reason='No action.')
        return answer,{},0
    while run.step(model):pass
    d=run.export()
    notes=[s for s in d['snapshots'] if s['state'].get('encounter_notes') and s['state']['encounter_notes'][-1]['event']==s['event']]
    assert notes and all(s['state']['encounter_notes'][-1]['text']=='I went swimming.' for s in notes)
    assert not any(e['kind'] in ('sent','read','appraise') for e in d['events'])
    for s in notes:
        assert all(not k.isdigit() for k in s['state']['seen'])
