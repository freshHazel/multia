"""Publish descriptive evidence only from the checksummed formal pair."""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.peer_choice.__main__ import load
from backend.peer_choice.gates import REGISTRY, mechanism
from backend.peer_choice.report import inspect_run
from backend.peer_choice.materials import stratum, inventory
from scripts.compare_pair import compare_v2

def table(path, columns, rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        out=csv.DictWriter(f,fieldnames=columns,lineterminator='\n')
        out.writeheader()
        for row in rows:
            out.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else v for k,v in row.items()})

def export(natural,control,root):
    pair=compare_v2(natural,control)
    for d in (natural,control):
        cfg=d['config']
        if (cfg['count'],cfg['days'],cfg['model'],cfg['revision'],cfg['provider'])!=(30,5,REGISTRY['model'],REGISTRY['revision'],'vllm') or not cfg['hardware_job_id']:
            raise ValueError('Formal Slurm pair required')
    if not mechanism(natural)['passed']:raise ValueError('Insufficient natural chains')
    root.mkdir(exist_ok=True)
    # Bind each matched row to the recorded submission events from both runs.
    def submissions(run):
        events = {e['id']: e for e in run['events']}
        invalid = {e['parent'] for e in events.values() if e['kind'] == 'validation_failed'}
        by_actor = {}
        for call in run['calls']:
            event = events[call['event']]
            response = call['response']
            if event['id'] in invalid or response.get('action') != 'submit':
                continue
            by_actor[event['actor']] = dict(course=response['course'], reason=response['reason'],
                                              minute=event['t'], event=event['id'])
        return by_actor
    network_choices, isolated_choices = submissions(natural), submissions(control)
    pair['course_names'] = {c['id']: c['name'] for c in natural['courses']}
    pair['students'] = [dict(student=actor, opening=s['private_opening']['course'],
                             name=s['name'], network=network_choices.get(actor),
                             isolation=isolated_choices.get(actor))
                        for actor, s in sorted((snap['actor'], snap['state']) for snap in control['snapshots'] if snap['event']==1)]
    (root/'paired.json').write_text(json.dumps(pair,indent=2))
    tables=defaultdict(list)
    columns={
        'agent_profile_summary':'student goal interest_led hours contacts lead_stratum q9 sharing',
        'initial_positions':'student preference reason tradeoff confidence questions observer_first',
        'action_opportunities':'student minute opportunity menu outcome reason',
        'conversations':'student minute conversation turn channel audience topic text reply_to capped',
        'evidence_flow':'student recipient delivery_event read_event appraisal_event source_root delivered read',
        'belief_transitions':'student previous_event source before after judgement',
        'decision_transitions':'student minute previous preference reason submission outcome',
        'silence_vs_missed':'student minute opportunity stratum category reason',
        'model_quality':'student task tokens seconds failure retry request_hash',
        'paired_comparison':'condition measure count unit',
        'question_coverage':'student question course dimension candidate_holders',
        'decision_evidence':'student goal opening final_leaning final_outcome submission official_reads peer_reads remaining_questions reason',
        'information_search':'student minute trigger_event route course target private_questions public_text',
        'course_information_contacts':'student contacted_students count q9_band',
        'intent_exposure':'student sender expressed_course first_read prior_leaning after_appraisal next_choice root'}
    manifests=[]
    for d in (natural,control):
        cfg=d['config'];rid=cfg['run_id']
        events={e['id']:e for e in d['events']}
        calls={c['event']:c for c in d['calls']}
        failures={e['parent']:e['payload']['reason'] for e in events.values() if e['kind']=='validation_failed'}
        opening={s['actor']:s for s in d['snapshots'] if (s['event']==1 if cfg['stage']=='isolation' else s['state'].get('private_opening',{}).get('event')==s['event'])}
        manifests.append(dict(run_id=rid,stage=cfg['stage'],job_id=cfg['hardware_job_id'],t0=d['t0_snapshot_hash'],protocol=cfg['protocol'],payload_sha256=d['payload_sha256']))
        def add(name,event,**values):
            tables[name].append(dict(run_id=rid,event_id=event,**values))
        for a,snap in opening.items():
            s=snap['state'];op=s['private_opening']
            add('agent_profile_summary',snap['event'],student=a,goal=s['goal'],interest_led=s['topic_led'],hours=s['free_hours'],contacts=len(s['contacts']),lead_stratum=stratum(s),q9=s['q9_band'],sharing=s['sharing_style'])
            add('initial_positions',snap['event'],student=a,preference=op['course'],reason=op['reason'],tradeoff=op['tradeoff'],confidence=op['confidence'],questions=op['questions'],observer_first=snap['ranking'][0]['course'])
        coverage=inventory(d['courses'],{a:v['state'] for a,v in opening.items()})
        for q in coverage['questions']:add('question_coverage',opening[q['student']]['event'],**q)
        previous={}
        for snap in d['snapshots']:
            a=snap['actor'];s=snap['state'];eid=snap['event'];prev=previous.get(a);previous[a]=snap
            if not prev:continue
            before=prev['state']
            if before['beliefs']!=s['beliefs']:
                add('belief_transitions',eid,student=a,previous_event=prev['event'],source=events[eid]['payload'].get('source'),
                    before=before['beliefs'],after=s['beliefs'],judgement=s.get('last_peer_assessment'))
            if any(before.get(k)!=s.get(k) for k in ('personal_leaning','choice','final_outcome','open_questions')):
                reason=calls.get(eid,{}).get('response',{}).get('reason')
                add('decision_transitions',eid,student=a,minute=snap['t'],previous=before.get('personal_leaning'),preference=s.get('personal_leaning'),reason=reason,submission=s.get('choice'),outcome=s.get('final_outcome'))
        receipts={(e['kind'],e['payload']['message'],e['actor']):e['id'] for e in events.values() if e['kind'] in ('delivered','read')}
        evaluated={(e['payload']['source'],e['actor']):e['id'] for e in events.values() if e['kind']=='appraise' and e['id'] not in failures}
        state_at={(s['actor'],s['event']):s['state'] for s in d['snapshots']}
        for a,last in previous.items():
            st=last['state']
            official_reads=[k for k in st['seen'] if k.startswith('handbook-')]
            peer_reads=[k for k,v in st['seen'].items() if k.isdigit() and v.get('sender')]
            add('decision_evidence',last['event'],student=a,goal=st['goal'],opening=opening[a]['state']['private_opening']['course'],
                final_leaning=st.get('personal_leaning'),final_outcome=st.get('final_outcome'),submission=st.get('choice'),
                official_reads=official_reads,peer_reads=peer_reads,remaining_questions=st['open_questions'],
                reason=st.get('submission_reason') or st.get('deadline_reason'))
        contacts=defaultdict(set)
        for e in events.values():
            eid=e['id'];a=e['actor'];kind=e['kind'];p=e['payload']
            c=calls.get(eid);r=c['response'] if c else {}
            if c:
                add('model_quality',eid,student=a,task=kind,tokens=c['usage'].get('total_tokens'),seconds=c['seconds'],failure=failures.get(eid),retry=bool(p.get('retry')),request_hash=c['context_hash'])
            if kind in ('opportunity','inbox_window','encounter','reply_opportunity','suppressed_by_condition','budget_exhausted'):
                menu=json.loads(c['usage']['request_context']['messages'][1]['content']).get('menu',[]) if c else []
                outcome='technical_failure' if eid in failures else r.get('action',kind if kind in ('budget_exhausted','suppressed_by_condition') else 'not_called')
                add('action_opportunities',eid,student=a,minute=e['t'],opportunity=kind,menu=menu,outcome=outcome,reason=r.get('reason'))
                if a and outcome in ('none','wait','hold','technical_failure','suppressed_by_condition','budget_exhausted','not_called'):
                    add('silence_vs_missed',eid,student=a,minute=e['t'],opportunity=kind,stratum=stratum(opening[a]['state']),category=outcome,reason=failures.get(eid) or r.get('reason') or ('沉默动机未知' if outcome=='none' else ''))
            if kind=='document_read' or (kind=='sent' and a and p['is_question']):
                request=calls[e['parent']]['usage']['request_context']
                ctx=json.loads(request['messages'][1]['content'])
                add('information_search',eid,student=a,minute=e['t'],trigger_event=e['parent'],
                    route='official handbook' if kind=='document_read' else p['channel'],
                    course=p.get('courses') or p.get('course'),target=p.get('audience'),private_questions=ctx['questions'],
                    public_text=p.get('text'))
            if kind=='sent':
                add('conversations',eid,student=a or 'environment',minute=e['t'],conversation=p['conversation'],turn=p['turn'],channel=p['channel'],audience=p['audience'],topic=p['topic_class'],text=p['text'],reply_to=p['reply_to'],capped=p['cap_reached'])
        for row in inspect_run(d)['messages']:
            mid=row['message'];a=row['to']
            sender=row['from_student']
            if sender and row['course_topic'] and row['read_at'] is not None:
                contacts[a].add(sender)
                contacts[sender].add(a)
            message=events[mid]['payload']
            if sender and message.get('intent') and row['read_at'] is not None:
                read_event=receipts['read',mid,a]
                appraisal=evaluated.get((str(mid),a))
                add('intent_exposure',mid,student=a,sender=sender,expressed_course=message['course'],
                    first_read=read_event,prior_leaning=state_at[a,read_event].get('personal_leaning'),
                    after_appraisal=state_at[a,appraisal].get('personal_leaning') if appraisal else None,
                    next_choice=previous[a]['state'].get('choice'),root=message['root'])
            add('evidence_flow',mid,student=row['from_student'] or 'environment',recipient=a,
                delivery_event=receipts.get(('delivered',mid,a)),read_event=receipts.get(('read',mid,a)),
                appraisal_event=evaluated.get((str(mid),a)),source_root=events[mid]['payload']['root'],delivered=row['delivered_at'],read=row['read_at'])
        for a,last in previous.items():
            add('course_information_contacts',last['event'],student=a,contacted_students=sorted(contacts[a]),
                count=len(contacts[a]),q9_band=opening[a]['state']['q9_band'])
        for measure,count in pair[cfg['stage']].items():
            add('paired_comparison',d['events'][-1]['id'],condition=cfg['stage'],measure=measure,count=count,unit='one network')
    for name,cols in columns.items():
        table(root/'tables'/(name+'.csv'),['run_id','event_id',*cols.split()],tables[name])
    table(root/'manifests/formal_runs.csv',list(manifests[0]),manifests)
    return pair,tables

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('natural');p.add_argument('control');p.add_argument('--out',type=Path,default=Path('research'))
    a=p.parse_args();export(load(a.natural),load(a.control),a.out)
