from backend.interaction.runtime import Run
from backend.interaction.population import ranking

def test_resume_and_permissions(tmp_path):
    path=tmp_path/'run'
    run=Run(path)
    run.initialize(dict(count=4,seed=7,days=3,budget=9,stage='pilot'))
    def model(c):
        s=c['state'];a=c['student']
        if a=='S01' and not s['actions']:
            action=dict(action='send',channel='multicast',recipients=['S02','S03'],text='I am considering Data Practice',course='1',intent='considering')
        elif a=='S02' and s['inbox']:action=dict(action='read',message=s['inbox'][0])
        elif c['trigger']=='appraise':
            action=dict(action='judge',source=c['source'],quote='considering',course='1',dimension='peer',value=.8)
        else:action=dict(action='wait')
        return action,{},0
    for _ in range(6):assert run.step(model)
    run.db.close();run=Run(path)
    while run.step(model):pass
    data=run.export()
    assert data['status']=='complete'
    assert [e['kind'] for e in data['events']].count('sent')==1
    assert [e['kind'] for e in data['events']].count('delivered')==2
    assert [e['kind'] for e in data['events']].count('read')==1
    for snap in data['snapshots']:
        if snap['actor']!='S02':assert not snap['state']['seen']
        assert snap['ranking']==ranking(snap['state'],data['courses'],snap['t'])

def simulate(tmp_path,policy,stage='network',count=74):
    run=Run(tmp_path/'run')
    run.initialize(dict(count=count,seed=12,days=4,budget=8,stage=stage))
    while run.step(lambda ctx:(policy(ctx),{},0)):pass
    from backend.interaction.analysis import audit
    data=run.export()
    assert audit(data)['validation']['passed']
    return data

def test_group_delivery_independent_of_reading(tmp_path):
    def policy(c):
        if c['student']=='S01' and c['time']==1:return dict(action='send',channel='group',course='1',text='Does anyone know the workload?')
        if c['student']=='S22' and c['state']['inbox']:return dict(action='read',message=c['state']['inbox'][0])
        return dict(action='wait')
    data=simulate(tmp_path,policy)
    from collections import Counter
    counts=Counter(e['kind'] for e in data['events'])
    assert (counts['sent'],counts['delivered'],counts['read'],counts['appraise'])==(1,73,1,1)

def test_private_evidence_and_handbook_release(tmp_path):
    def policy(c):
        if c['student']=='S01':
            if c['time']==1:return dict(action='plan',delay=1800)
            if not c['state']['seen']:return dict(action='consult',course='1')
            return dict(action='judge',source='handbook-1',course='1',quote='presentation',dimension='assessment',value=.8)
        if c['student']=='S02':return dict(action='consult',course='1')
        return dict(action='send',course='1',source='handbook-1',channel='group',text='excerpt')
    data=simulate(tmp_path,policy,count=4)
    assert not any(e['kind']=='sent' for e in data['events'])
    assert {e['actor'] for e in data['events'] if e['kind']=='document_read'}=={'S01'}
    assert any(s['state']['beliefs']['1']['assessment']['source']=='handbook-1' for s in data['snapshots'])

def test_isolation_and_ineligible_commit(tmp_path):
    def policy(c):
        excluded=next((r for r in c['ranking'] if r['excluded']),None)
        if excluded:return dict(action='commit',course=excluded['course'])
        return dict(action='send',course='1',channel='group',text='Hello')
    data=simulate(tmp_path,policy,stage='isolation',count=4)
    assert sum(e['kind']=='invalid_response' for e in data['events'])==4
    assert all(s['state']['commitment']!='decided' for s in data['snapshots'])

def test_partial_forward_and_duplicate_root(tmp_path):
    def policy(c):
        a=c['student'];s=c['state']
        if a=='S01' and c['time']==1:
            return dict(action='send',channel='direct',recipients=['S02'],course='1',text='I like projects. My internship plan is private.')
        if s['inbox']:return dict(action='read',message=s['inbox'][0])
        if c['trigger']=='appraise' and a=='S02':
            return dict(action='send',channel='direct',recipients=['S03'],text='They like projects.',source=c['source'],course='1')
        return dict(action='wait')
    data=simulate(tmp_path,policy,count=4)
    sent=[e for e in data['events'] if e['kind']=='sent']
    assert len(sent)==2 and sent[0]['payload']['root']==sent[1]['payload']['root']
    for s in data['snapshots']:
        if s['actor']=='S03':assert 'internship' not in str(s['state']['seen'])
        if s['actor']=='S04':assert not s['state']['seen']

def test_reply_and_unread_expiry(tmp_path):
    def policy(c):
        s=c['state']
        if c['student']=='S01' and c['time']==1:
            return dict(action='send',channel='group',speech='question',course='1',text='Is the workload known?')
        if c['student']=='S02' and s['inbox']:return dict(action='read',message=s['inbox'][0])
        if c['student']=='S02' and c['trigger']=='appraise':
            return dict(action='send',channel='direct',recipients=['S01'],course='1',text='I do not know.',
                        speech='reply',outcome='unknown',reply_to=c['source'])
        return dict(action='wait')
    data=simulate(tmp_path,policy,count=4)
    end={s['actor']:s['state'] for s in data['snapshots']}
    assert next(iter(end['S02']['questions'].values()))['status']=='unknown'
    assert next(iter(end['S03']['questions'].values()))['status']=='expired'

def test_transport_failure_has_bounded_retry(tmp_path):
    import httpx
    run=Run(tmp_path/'fail')
    run.initialize(dict(count=4,days=4,stage='pilot',seed=3,budget=4))
    def unavailable(ctx):raise httpx.ReadTimeout('model timed out')
    while run.step(unavailable):pass
    data=run.export()
    assert len(data['calls'])==8
    assert sum(e['kind']=='request_failed' for e in data['events'])==8
    assert all(c['usage']['unavailable'] for c in data['calls'])

def test_schema_requires_course_and_read_only_sources(tmp_path):
    from backend.interaction.inference import action_schema
    ctx=dict(ranking=[dict(course='1',excluded=[]),dict(course='2',excluded=['timetable'])],
             isolation=False,state=dict(contacts={'S02':.8},inbox=[7],seen={}),handbooks_available=False)
    options={schema['properties']['action']['enum'][0]:schema for schema in action_schema(ctx)['oneOf']}
    assert 'course' in options['commit']['required']
    assert options['commit']['properties']['course']['enum']==['1']
    assert 'consult' not in options and 'judge' not in options
    assert options['read']['properties']['message']['enum']==[7]

def test_peer_term_expires_and_respects_constraints():
    from backend.interaction.population import population
    courses,agents=population(4,3);s=agents['S01']
    s['known_intentions']['S02']=dict(course='1',sent=1,strength=1)
    s['profile']['unavailable_slots']=[]
    at=lambda t:next(r for r in ranking(s,courses,t) if r['course']=='1')
    assert at(2)['peer']==s['peer_weight']*s['contacts']['S02']
    assert at(1+4320)['peer']==0
    s['profile']['unavailable_slots']=['1']
    assert at(2)['peer']==0 and at(2)['excluded']

def test_guided_channel_cardinality():
    from backend.interaction.inference import action_schema
    ctx=dict(ranking=[dict(course='1',excluded=[])],isolation=False,
             state=dict(contacts={'S02':.8,'S03':.3},inbox=[],seen={}),handbooks_available=False)
    routes={}
    for branch in action_schema(ctx)['oneOf']:
        fields=branch['properties']
        if fields['action']['enum']==['send']:
            limits=fields['recipients']
            routes[fields['channel']['enum'][0]]=(limits['minItems'],limits['maxItems'])
    assert routes=={'direct':(1,1),'multicast':(2,2),'group':(0,0)}

def test_release_wakes_only_subscriber(tmp_path):
    def policy(c):
        if c['student']=='S01' and c['time']==1:return dict(action='wait',notify='handbook_release')
        if c.get('notification'):return dict(action='consult',course='1')
        return dict(action='wait')
    data=simulate(tmp_path,policy,count=4)
    notices=[e for e in data['events'] if e['payload'].get('notification')]
    assert [(e['actor'],e['t']) for e in notices]==[('S01',1440)]
    assert sum(e['kind']=='document_read' for e in data['events'])==1

def test_wait_requires_explicit_notification_preference():
    from backend.interaction.inference import action_schema
    ctx=dict(ranking=[dict(course='1',excluded=[])],isolation=True,state=dict(contacts={},inbox=[],seen={}),handbooks_available=False)
    wait=next(b for b in action_schema(ctx)['oneOf'] if b['properties']['action']['enum']==['wait'])
    assert 'notify' in wait['required']
    assert set(wait['properties']['notify']['enum'])=={'none','handbook_release'}

def test_unsolicited_reply_needs_a_read_question(tmp_path):
    def policy(c):
        if c['student']=='S01':
            return dict(action='send',channel='group',course='2',text='Yes.',speech='reply')
        return dict(action='wait')
    data=simulate(tmp_path,policy,count=4)
    assert not any(e['kind']=='sent' for e in data['events'])
    assert [e['payload']['error'] for e in data['events'] if e['kind']=='invalid_response']==['reply requires a read question']

def test_same_handbook_edition_does_not_retrigger_appraisal(tmp_path):
    def policy(c):
        if c['student']!='S01':return dict(action='wait')
        if not c['handbooks_available']:return dict(action='wait',notify='handbook_release')
        return dict(action='consult',course='1')
    data=simulate(tmp_path,policy,count=4)
    assert [e['kind'] for e in data['events']].count('document_read')==2
    assert [e['kind'] for e in data['events']].count('appraise')==1
    assert not any(e['kind']=='budget_exhausted' for e in data['events'])

def test_invited_pair_and_private_control(tmp_path):
    from backend.interaction.inference import action_schema
    from scripts.audit_sources import audit
    from scripts.compare_pair import compare

    def policy(c):
        options=action_schema(c)
        if c.get('discussion_turn'):
            assert options['properties']['action']['enum']==['position']
            course=next(r['course'] for r in c['ranking'] if not r['excluded'])
            note=dict(action='position',course=course,text='This is my current preference.')
            if c.get('source'):note.update(peer_quote='my current preference',text='I still prefer my current option.')
            return note,{},0
        if c['trigger']=='final_review':
            assert {b['properties']['action']['enum'][0] for b in options['oneOf']}=={'commit','wait'}
            return dict(action='wait'),{},0
        if c['trigger']=='appraise' and c['source'].startswith('handbook-'):
            consult=next(b for b in options['oneOf'] if b['properties']['action']['enum']==['consult'])
            assert c['source'][9:] not in consult['properties']['course']['enum']
        if c['trigger']=='opportunity' and c['handbooks_available']:
            return dict(action='consult',course='1'),{},0
        return dict(action='wait',notify='handbook_release'),{},0

    from backend.interaction.analysis import audit as score_audit
    runs=[]
    for stage in ('pilot-exchange','isolation'):
        path=tmp_path/stage
        run=Run(path)
        run.initialize(dict(stage=stage,baseline='pilot-exchange',run_id=stage,discussion='invited-pair-v1',
                            days=3,count=4,seed=42,budget=5,protocol='fmp-time-1',code_hash='test',
                            model='contract',revision='test',documents={'1': {'text':'Example.','available':1440}}))
        for _ in range(7):assert run.step(policy)
        run.db.close()
        run=Run(path)
        while run.step(policy):pass
        d=run.export()
        assert audit(d)['passed']
        d['analysis']=score_audit(d)
        runs.append(d)
        final_calls={c['event'] for c in d['calls']}
        assert len([e for e in d['events'] if e['kind']=='final_review' and e['id'] in final_calls])==4
        assert all(s['state']['actions']<=5 for s in d['snapshots'])
    stats=compare(*runs)
    assert stats['network']['invited_messages']==2
    assert stats['isolation']['messages']==0
    sent=[e for e in runs[0]['events'] if e['kind']=='sent']
    assert sent[1]['payload']['responds_to']==str(sent[0]['id'])
    assert sent[1]['payload']['conversation']==sent[0]['payload']['conversation']
    assert stats['network']['read_receipts']==2

def test_copied_reply_is_retried_without_publishing_it(tmp_path):
    run=Run(tmp_path/'copied')
    run.initialize(dict(stage='pilot-exchange',discussion='invited-pair-v1',days=3,count=4,seed=42,budget=5))
    def model(ctx):
        if not ctx.get('discussion_turn'):return dict(action='wait'),{},0
        c=ctx['ranking'][0]['course']
        text='I prefer practical work.'
        result=dict(action='position',course=c,text=text)
        if ctx.get('source'):
            result['peer_quote']='practical work'
            if ctx.get('retry'):result['text']='I prefer an individual assessment.'
        return result,{},0
    while run.step(model):pass
    d=run.export()
    sent=[e for e in d['events'] if e['kind']=='sent']
    assert len(sent)==2 and sent[0]['payload']['text']!=sent[1]['payload']['text']
    assert sum(e['kind']=='invalid_response' for e in d['events'])==1
