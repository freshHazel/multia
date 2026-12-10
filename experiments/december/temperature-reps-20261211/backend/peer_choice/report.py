"""Trace individual opportunities before aggregating exposure or silence."""
import json
import re
from collections import Counter,defaultdict
from pathlib import Path

from ..decision import constraints
from ..interaction.analysis import audit
from ..interaction.request_audit import check_request
from . import VERSION
from .design import end_minute
from .engine import CAP, DECISIONS, awake
from .materials import stratum


def inspect_run(d):
    if d['config']['protocol']!=VERSION:raise ValueError('incompatible protocol')
    events=d['events'];by_id={e['id']:e for e in events}
    calls={c['event']:c for c in d['calls']}
    children=defaultdict(list)
    for e in events:children[e['parent']].append(e)
    failed={e['parent'] for e in events if e['kind']=='validation_failed'}
    final={s['actor']:s['state'] for s in d['snapshots']}
    deliveries={(e['payload']['message'],e['actor']):e for e in events if e['kind']=='delivered'}
    reads={(e['payload']['message'],e['actor']):e for e in events if e['kind']=='read'}
    errors=[];cases=[];messages=[];affected=set();channels=Counter()
    replies=defaultdict(list)
    snapshots={(s['event'],s['actor']):s['state'] for s in d['snapshots']}
    for e in events:
        if e['kind']=='reply_opportunity' and not e['payload'].get('retry'):replies[(int(e['payload']['source']),e['actor'])].append(e)
    for e in events:
        k=e['kind'];p=e['payload'];i=e['id'];actor=e['actor']
        if k=='encounter' and not p.get('retry'):
            response=calls.get(i,{}).get('response',{})
            outcome='validation_failed' if i in failed else response.get('action','missing')
            if outcome=='missing':errors.append(['missing_encounter_decision',i])
            if outcome=='send' and not any(c['kind']=='sent' for c in children[i]):
                errors.append(['missing_send',i])
            cases.append(dict(event=i,t=e['t'],actor=actor,partner=p['partner'],outcome=outcome,
                              reason=response.get('reason') or ('沉默动机未知' if outcome=='none' else ''),turns=[]))
        if k=='document_read':channels['handbook']+=1
        if k!='sent':continue
        channels[p['channel']]+=1
        if p['channel']=='encounter' and (len(p['audience'])!=1 or not awake(final[p['audience'][0]],e['t'])):
            errors.append(['encounter_recipient',i])
        origin=by_id[e['parent']]
        if p['channel']=='encounter' and p['audience']!=[origin['payload'].get('partner')]:errors.append(['encounter_privacy',i])
        for dest in p['audience']:
            dl=deliveries.get((i,dest));rd=reads.get((i,dest));ops=replies[(i,dest)]
            if not dl or p['channel']=='encounter' and (dl['t']!=e['t'] or not rd or rd['t']!=dl['t']):errors.append(['missing_or_late_delivery',i,dest])
            group_question = d['config'].get('group_reply_choice') and p['channel']=='group'
            expected=bool(rd and (actor or group_question) and (p['is_question'] or p['channel']=='encounter') and not p['cap_reached'])
            if len(ops)!=int(expected):errors.append(['reply_opportunity',i,dest])
            if p['turn']>CAP or p['cap_reached']!=(p['turn']==CAP):errors.append(['turn_cap',i])
            row=dict(message=i,from_student=actor,to=dest,text=p['text'],sent_at=e['t'],channel=p['channel'],
                     origin=p['origin'],course_topic=p['course_topic'],question=p['is_question'],turn=p['turn'],
                     cap_reached=p['cap_reached'],conversation=p['conversation'],delivered_at=dl and dl['t'],
                     read_at=rd and rd['t'],reply_opportunity=ops and ops[0]['id'] or None,
                     reply_action=('validation_failed' if ops[0]['id'] in failed else calls.get(ops[0]['id'],{}).get('response',{}).get('action')) if ops else None)
            messages.append(row)
            if actor and p['course_topic']:
                affected.add(actor)
                if rd:affected.add(dest)
    for c in cases:c['turns']=[row for row in messages if row['conversation']==c['event']]
    conversations=defaultdict(list)
    for row in messages:
        conversations[row['conversation']].append(row)
    endings={}
    for group,rows in conversations.items():
        last=max(rows,key=lambda x:(x['turn'],x['message']))
        reason='expired' if d['status']=='complete' else 'pending'
        if last['cap_reached']:reason='turn_cap'
        elif last['reply_action']=='validation_failed':reason='model_failed'
        elif last['reply_action']=='none':reason='declined'
        elif re.search(r"\b(?:I don.t know|I am not sure|I.m not sure)\b",last['text'],re.I):reason='unknown'
        elif last['turn']>1 and not last['question']:reason='answered'
        endings[group]=dict(last_message=last['message'],termination=reason,
                            actual_utterances=len({r['message'] for r in rows}),origin='posthoc_rules')
    strata=defaultdict(Counter)
    for a,s in final.items():
        g=strata[stratum(s)];g['students']+=1;g['participated']+=int(a in affected)
    for e in events:
        if e['actor'] and e['kind'] in ('document_read','read','sent'):
            strata[stratum(final[e['actor']])][e['kind']]+=1
    for c in cases:strata[stratum(final[c['actor']])][c['outcome']]+=1
    for c in calls.values():
        ev=by_id[c['event']]
        if ev['kind'] in DECISIONS and not awake(final[ev['actor']],ev['t']):errors.append(['sleep',ev['id']])
        req=c['usage']['request_context'];ctx=json.loads(req['messages'][1]['content'])
        if check_request({'messages':req['messages'],'format':req['schema']}):errors.append(['observer_leak',ev['id']])
        raw=c['usage'].get('request')
        if raw and (raw['messages']!=req['messages'] or raw.get('guided_json',raw.get('format'))!=req['schema']):
            errors.append(['transport_mismatch',ev['id']])
        state=snapshots[(ev['id'],ev['actor'])]
        if d['config'].get('appraisal_protocol')=='v2' and ev['kind']=='appraise':
            from .appraisal_v2 import sentences,evaluate
            source=ev['payload']['source']
            material=state['seen'].get(source,{})
            expected={k:v['text'] for k,v in sentences(source,material.get('text','')).items()}
            if (not expected or ctx.get('read_sentences')!=expected or material.get('read',-1)>ev['t']
                    or ctx.get('source_id')!=source or ctx.get('appraisal_protocol')!='v2'):
                errors.append(['invalid_read_sentences',ev['id']])
            if ctx.get('appraisal_protocol')=='v2':
                result=evaluate(req,c['response'],2 if ev['payload'].get('retry') else 1)
                if result!=c['usage'].get('appraisal_v2'):errors.append(['invalid_claim_receipt',ev['id']])
        shown=dict(ctx.get('evidence',{}))
        if ctx.get('source_id'):shown[ctx['source_id']]=ctx['source']
        for key,rec in shown.items():
            expected=state['seen'].get(key,{})
            if any(rec.get(f)!=expected.get(f) for f in ('text','sender','course','source_type','year')):
                errors.append(['changed_or_foreign_evidence',ev['id'],key])
        for preview in ctx.get('inbox',[]):
            allowed = {'id','sender','is_question','channel'}
            if 'reply_to_my_question' in preview and d['config'].get('reply_notifications'):
                mid = str(preview.get('id', ''))
                msg = by_id.get(int(mid)) if mid.isdecimal() else None
                question = by_id.get(msg['payload'].get('reply_to')) if msg and msg['kind']=='sent' else None
                if (preview['reply_to_my_question'] is True and question and question['kind']=='sent'
                        and question['actor']==ev['actor'] and question['payload'].get('is_question')
                        and (int(mid),ev['actor']) in deliveries):
                    allowed.add('reply_to_my_question')
            if set(preview)!=allowed:
                errors.append(['unread_preview',ev['id']])
        for key in [*shown,ev['payload'].get('source','')]:
            if str(key).isdigit():
                read=reads.get((int(key),ev['actor']))
                if not read or (read['t'],read['id'])>(ev['t'],ev['id']):errors.append(['invisible_source',ev['id'],key])
    if d['config'].get('require_deadline_choice') and any(e['kind']=='deadline' for e in events):
        submissions = defaultdict(list)
        for event_id, call in calls.items():
            response = call['response']
            if event_id not in failed and response.get('action') == 'submit':
                event = by_id[event_id]
                submissions[event['actor']].append((event['t'], response.get('course')))
        deadline = end_minute(d['config']['days'])
        if len(final) != d['config']['count']:
            errors.append(['deadline_population', len(final)])
        for actor, state in final.items():
            choice = state.get('choice')
            records = submissions[actor]
            eligible = [c['id'] for c in d['courses'] if not constraints(state['profile'], c)]
            if (len(records) != 1 or not d['config'].get('submission_open_minute',0)<=records[0][0]<=deadline
                    or records[0][1] != choice
                    or choice not in eligible or state.get('final_outcome') != 'submitted'):
                errors.append(['required_deadline_submission', actor])
    return dict(cases=cases,messages=messages,conversation_endings=endings,strata=strata,channels=channels,participated=sorted(affected),errors=errors)


def audit_run(d):
    result=audit(d)
    extra=inspect_run(d)
    result['validation']['errors']+=extra['errors']
    result['validation']['passed']=not result['validation']['errors']
    return result


def publish(d,folder):
    info=inspect_run(d)
    def save(name,obj):
        (folder/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2))
    save('encounter-cases.json',info['cases'][:5])
    save('message-lifecycle.json',info['messages'])
    save('conversation-outcomes.json',info['conversation_endings'])
    by_id={e['id']:e for e in d['events']}
    calls={c['event']:c['response'] for c in d['calls']}
    chains=defaultdict(list)
    for s in d['snapshots']:
        e=by_id[s['event']];a=s['actor'];st=s['state']
        if s['event'] in calls or e['kind'] in ('read','document_read','validation_failed','availability_changed'):
            chains[a].append(dict(event=e['id'],minute=e['t'],stage=e['kind'],trigger=e['payload'],
                response=calls.get(e['id']),private_leaning=st.get('personal_leaning'),
                observer_first=next((r['course'] for r in s['ranking'] if not r['excluded']),None),
                submitted=st.get('choice'),questions=st['open_questions']))
            if 'situation' in st:
                chains[a][-1]['situation']=st['situation']
                action=st.get('last_situated_action')
                if action and action['event']==e['id']:
                    chains[a][-1]['executed_action']=action
            review=st.get('last_preference_review')
            if review and review['event']==e['id']:
                chains[a][-1]['preference_review']=review
    save('decision-trajectories.json',chains)
    if d['config'].get('profile_version')==4:
        readers=[]
        for actor,chain in chains.items():
            reads=[x for x in chain if x['stage']=='read' and not x['submitted']
                   and by_id[x['trigger']['message']]['actor']]
            if not reads:continue
            reviews=[x['preference_review'] for x in chain if 'preference_review' in x]
            final=chain[-1]['submitted']
            initial=next(s['state']['private_opening']['course'] for s in d['snapshots']
                         if s['actor']==actor and s['state'].get('private_opening'))
            readers.append(dict(student=actor,read_events=[x['event'] for x in reads],
                reviews=[v['event'] for v in reviews],reason_revised=any(v['effect']=='revise' for v in reviews),
                leaning_changed=any(v['before']['leaning']!=v['after']['leaning'] for v in reviews),
                opening=initial,submitted=final,final_differs_from_opening=bool(final) and final!=initial))
        exposure=dict(pre_submission_readers=len(readers),students=readers,
            counts={k:sum(s[k] for s in readers) for k in ('reason_revised','leaning_changed','final_differs_from_opening')})
        if 'submission_open_minute' in d['config']:
            submitted_at={}
            for snap in d['snapshots']:
                if snap['state'].get('choice'):
                    submitted_at.setdefault(snap['actor'],(snap['t'],snap['event']))
            deliveries=[e for e in d['events'] if e['kind']=='delivered'
                        and by_id[e['payload']['message']]['actor']
                        and (e['t'],e['id'])<submitted_at.get(e['actor'],(float('inf'),0))]
            exposure.update(submission_open_minute=d['config']['submission_open_minute'],
                pre_submission_recipients=len({e['actor'] for e in deliveries}),
                pre_submission_deliveries=len(deliveries),pre_submission_reads=sum(len(s['read_events']) for s in readers),
                pre_submission_appraisers=sum(bool(s['reviews']) for s in readers),
                pre_submission_appraisals=sum(len(s['reviews']) for s in readers))
        save('peer-preferences.json',exposure)
    calls_v2={c['event']:c['usage'].get('appraisal_v2',{}).get('claims',[]) for c in d['calls']}
    pathways=[]
    for a,chain in chains.items():
        for item in chain:
            if item['stage']!='appraise':continue
            source=item['trigger'].get('source','')
            if not source.isdigit():continue
            message=by_id[int(source)]
            if not message['actor']:continue
            response=item['response'] or {}
            later=[x for x in chain if (x['minute'],x['event'])>(item['minute'],item['event'])
                   and x['stage'] in ('opportunity','reply_opportunity') and (x['response'] or {}).get('action')=='send'
                   and ('situation' not in x or x.get('executed_action',{}).get('action')=='send')]
            pathways.append(dict(student=a,message=int(source),sender=message['actor'],explicit_intent=message['payload'].get('intent',''),
                claims=([c for c in calls_v2.get(item['event'],[]) if c['adopted']]
                        if d['config'].get('appraisal_protocol')=='v2' else response.get('claims',[])),private_leaning=item['private_leaning'],
                later_sends=[x['event'] for x in later],origin='observed sequence; temporal order alone does not establish influence'))
    save('peer-judgements.json',pathways)
    save('summary.json',dict(protocol=VERSION,stage=d['config']['stage'],students=d['config']['count'],
         participation_definition='Students who sent or read a course-related student utterance. Environment messages excluded.',
         participants=len(info['participated']),survey_reference=[69,74],strata=info['strata'],
         messages_by_channel=info['channels'],handbook_reads=sum(e['kind']=='document_read' for e in d['events']),
         failures=[e for e in d['events'] if e['kind']=='validation_failed'],mechanism_errors=info['errors'],
         silence=[c for c in info['cases'] if c['outcome']=='none']))
