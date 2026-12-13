"""Check observed outcomes and collect a separate post-registration response."""
import json
import os
import sqlite3
import sys
from collections import Counter
from backend.peer_choice.__main__ import load, location, write
from backend.peer_choice.appraisal_analysis import analysis
from backend.peer_choice.appraisal_v2 import sentences
from backend.peer_choice.evidence_gate import classify, INFORMATIVE
from backend.peer_choice.message_submission import prompt, ask_model
from backend.peer_choice.model import Transport, fields, enum, TEXT

def sharing_metrics(events, states):
    holders={a for a,s in states.items() if any(r['source_type'] in ('relayed','firsthand') for r in s['seen'].values())}
    shared=set()
    opportunities=Counter()
    decisions=Counter()
    courses=Counter(dict.fromkeys(('C01','C02','C03','C04','unassigned'),0))
    for e in events.values():
        p=e['payload']
        if e['kind']=='share_opportunity':
            if not p.get('retry'):
                opportunities[e['actor']]+=1
            if 'outcome' in p:
                decisions[p['outcome']['action']]+=1
        elif e['kind']=='sent' and e['actor'] and any(classify(r['text']) in ('relayed','experience')
                for r in sentences('m',p['text']).values()):
            shared.add(e['actor'])
            for course in set(p.get('courses',[])) or {p.get('course') or 'unassigned'}:
                courses[course]+=1
    return dict(holders=len(holders),holders_shared=len(holders & shared),share_opportunities=sum(opportunities.values()),
                one_per_holder=opportunities==Counter(holders),share_group=decisions['share_group'],
                share_contact=decisions['share_contact'],share_none=decisions['none'],experience_messages_by_course=dict(courses))

def sharing_checks(cfg,report):
    reasons=[]
    if (report['claim_pass_rate'] or 0)<.95 or report['invalid_updates'] or report['completed_course_choices']:
        reasons.append('appraisal or eligibility check failed')
    if cfg.get('ablation_of') or cfg['stage']=='isolation':
        return reasons
    if not report['one_per_holder'] or report['share_opportunities']!=report['holders']:
        reasons.append('dedicated opportunities did not match holders')
    if sum(report[k] for k in ('share_group','share_contact','share_none'))!=report['share_opportunities']:
        reasons.append('missing sharing decision')
    pilot=cfg['stage']=='pilot'
    if report['experience_messages']<(1 if pilot else 10):
        reasons.append('too few experience messages')
    if report['holders_shared']<(1 if pilot else report['holders']/2):
        reasons.append('too few holders shared')
    return reasons

def review(rid):
    run=load(rid)
    cfg=run['config']
    folder=location(rid)
    events={e['id']:e for e in run['events']}
    states={s['actor']:s['state'] for s in run['snapshots']}
    failed={e['parent'] for e in events.values() if e['kind']=='validation_failed'}
    submissions={events[c['event']]['actor']:c for c in run['calls']
                 if c['response'].get('action')=='submit' and c['event'] not in failed}
    assert len(submissions)==cfg['count']
    model=Transport(dict(cfg,endpoint=os.environ['FMP_ENDPOINT']))
    with sqlite3.connect(folder/'post-submission.sqlite') as db:
        db.execute('create table if not exists calls(hash text primary key,request text,answer text,usage text)')
        answers={}
        for actor,c in submissions.items():
            view=json.loads(c['usage']['request_context']['messages'][1]['content'])
            view['submitted_decision']=c['response']
            if cfg.get('submission_citation_revision') == 2:
                view['submitted_decision']=dict(c['response'],evidence_used=states[actor]['submission_evidence'])
            question=prompt('Your submission has been recorded. Did an unanswered course-choice question still matter to you when you submitted? If so, state one.',view,
                            dict(oneOf=[fields(status=enum(['none'])),fields(status=enum(['unresolved']),question=TEXT)]),cfg['seed'])
            answer,key=ask_model(db,model,question)
            answers[actor]=dict(answer,call=key)
        write(folder/'remaining-questions.json',answers)
    measured=analysis(run)
    counts=measured['counts']
    messages=[e for e in events.values() if e['kind']=='sent' and e['actor']]
    experience=sum(any(classify(row['text']) in ('experience','relayed') for row in sentences('m',e['payload']['text']).values()) for e in messages)
    invalid=0
    updates=before=0
    for c in run['calls']:
        e=events[c['event']]
        for claim in c['usage'].get('appraisal_v2',{}).get('claims',[]):
            if not claim['adopted'] or claim['action']=='maintain':
                continue
            if cfg.get('evidence_gate') and claim['dimension']!='peer' and not set(claim['evidence_types'])<=INFORMATIVE:
                invalid+=1
    for s in run['snapshots']:
        appraisal=s['state'].get('last_peer_assessment',{})
        if appraisal.get('event')!=s['event']:
            continue
        for claim in appraisal.get('claims',[]):
            if claim.get('status')=='evaluated_updated':
                updates+=1
                sub=events[submissions[s['actor']]['event']]
                before+=(s['t'],s['event'])<(sub['t'],sub['id'])
    report=dict(claim_pass_rate=counts['claim_pass_rate'],experience_messages=experience,
                invalid_updates=invalid,completed_course_choices=sum(s['choice'] in s['profile']['completed_courses'] for s in states.values()),
                updates=updates,updates_before_submission=before,
                cited_at_submission=sum(bool(s.get('submission_evidence')) for s in states.values()),
                changed_from_opening=sum(s['choice']!=s['private_opening']['course'] for s in states.values()))
    if cfg.get('submission_citation_revision') == 2:
        report.update(
            submission_evidence_deduplicated=sum(c['usage']['submission_evidence_deduplicated'] for c in submissions.values()),
            submission_evidence_invalid=sum(len(c['usage']['submission_evidence_invalid']) for c in submissions.values()),
            own_experience_citers=sum('experience-'+actor in state['submission_evidence'] for actor,state in states.items()))
    receipts = [row['claim'].get('deduplicated_ids', 0) for row in measured['claims']]
    report['deduplicated_claims'] = sum(count > 0 for count in receipts)
    report['deduplicated_ids'] = sum(receipts)
    report['submitted_students']=len(submissions)
    report['student_messages']=len(messages)
    report['private_reviews']=sum(e['kind']=='private_reconsideration' for e in events.values())
    report['wait_actions']=sum(c['response'].get('action')=='wait' and c['event'] not in failed for c in run['calls'])
    if cfg.get('ablation_of'):
        baseline=load(cfg['ablation_of'])
        assert baseline['t0_snapshot_hash']==run['t0_snapshot_hash']==cfg['opening_hash']
        ref={s['actor']:s['state'] for s in baseline['snapshots']}
        report.update(code_hash=cfg['code_hash'], baseline_code_hash=baseline['config']['code_hash'])
        report['opening_hash']=run['t0_snapshot_hash']
        report['different_final_choices']=[a for a in states if ref[a]['choice']!=states[a]['choice']]
        contexts=[json.loads(c['usage']['request_context']['messages'][1]['content']) for c in run['calls']]
        if cfg['ablation_mode']=='noreview':
            assert report['private_reviews']==0 and all('own_recent_review' not in c for c in contexts)
        else:
            assert all('my_assessed_course_attributes' not in c for c in contexts)
    if cfg.get('share_opportunity'):
        report.update(sharing_metrics(events,states))
        reasons=sharing_checks(cfg,report)
        report.update(acceptance=not reasons,acceptance_reasons=reasons)
    write(folder/'v4e-quality.json',report)
    print(report,flush=True)
    if cfg.get('share_opportunity'):
        if reasons and (cfg['stage']=='pilot' or 'appraisal or eligibility check failed' in reasons):
            raise SystemExit('Quality checks failed: '+', '.join(reasons))
    elif cfg['stage']=='pilot' and not ((report['claim_pass_rate'] or 0)>=.95 and experience>=2 and invalid==0 and report['completed_course_choices']==0):
        raise SystemExit('Pilot quality gate failed')
if __name__=='__main__':
    review(sys.argv[1])
