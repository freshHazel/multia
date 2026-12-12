"""Let students talk and submit freely after a mutually acceptable study opportunity."""
import argparse
import copy
import json
import os
import sqlite3
from pathlib import Path

from .engine import Study, digest
from .model import Transport, TEXT, enum, fields, matches, prepare
from .partner_submission import checkpoint


def decide(db, transport, student, request):
    key=digest(request)
    old=db.execute('select response from conversations where request_hash=?',(key,)).fetchone()
    if old:
        answer = json.loads(old[0])
        if not matches(request['schema'], answer):
            raise ValueError(('cached response outside schema', key))
        return answer
    for _ in range(2):
        response,usage,_=transport(request)
        if matches(request['schema'],response):
            with db:
                db.execute('insert into conversations values(?,?,?,?,?)',
                           (key,student,json.dumps(request),json.dumps(response),json.dumps(usage)))
            return response
    raise ValueError((student,response))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    cfg,cards,states,minute=checkpoint(args.archive)
    db=sqlite3.connect(args.output/'study.sqlite',timeout=180)
    meta=json.loads(db.execute('select data from provenance where id=1').fetchone()[0])
    if meta['checkpoint']!=digest(states) or meta['revision']!=os.environ['FMP_MODEL_REVISION']:
        raise ValueError('checkpoint or model version differs from conditional ballots')
    transport=Transport(dict(cfg,model=meta['model'],provider=os.environ.get('FMP_PROVIDER','ollama'),
                             endpoint=os.environ.get('FMP_ENDPOINT','http://127.0.0.1:11475')))
    db.execute('create table if not exists conversations(request_hash text primary key,student text,request text,response text,usage text)')
    offers={a:(b,c) for a,b,c in db.execute("select student,partner,choice from submissions where arm='partner' and partner!=''")}
    ballots={a:json.loads(v) for a,v in db.execute('select student,answer from ballots')}
    if set(states)!=set(ballots):
        raise ValueError('incomplete conditional ballots')
    requests={}
    messages={}
    for a in sorted(states):
        req=prepare(cards,states[a],dict(t=minute,kind='deadline_final',actor=a,payload={}),cfg)
        ctx=json.loads(req['messages'][1]['content'])
        ctx['personal_study_preference']='In this scenario reliable mutual study support has high personal value. It is optional for every course.'
        ctx['my_earlier_plan']=ballots[a]
        req['messages'][1]['content']=json.dumps(ctx)
        requests[a]=req
        if a in offers:
            b,course=offers[a]
            ctx=dict(ctx,task='speak_to_contact',contact=b,mutually_acceptable_course=course)
            ctx.pop('menu')
            talk=dict(seed=cfg['seed'],messages=[
                dict(role='system',content='This is a voluntary conversation before registration. You can pass or invite this contact to study with you in the indicated course. If inviting, write a brief private message proposing practical study support. Speak for yourself; each of you will later file a separate final choice.'),
                dict(role='user',content=json.dumps(ctx))],
                schema=dict(oneOf=[fields(action=enum(['pass'])),fields(action=enum(['invite']),text=TEXT)]))
            speech=decide(db,transport,a,talk)
            if speech['action']=='invite':
                messages[b]=dict(sender=a,course=course,text=speech['text'])
    results={}
    study=Study(':memory:',cfg)
    try:
        for arm in ('no_final_invitation','free_submission'):
            results[arm]={}
            for a in sorted(states):
                req=copy.deepcopy(requests[a])
                ctx=json.loads(req['messages'][1]['content'])
                received=messages.get(a) if arm=='free_submission' else None
                ctx['received_study_invitation']=received
                req['messages'][1]['content']=json.dumps(ctx)
                req['messages'][0]['content']+=(' File your own final registration now. Your earlier plan expressed '
                      'what you wanted alone and with a partner. A personal invitation is an opportunity to act on that '
                      'preference. Both parties decide independently. Weigh the actual message, if any, against your '
                      'priorities. You may submit any eligible course. In the reason identify what decided your choice.')
                response=decide(db,transport,a,req)
                state=copy.deepcopy(states[a])
                study.apply(dict(id=1,kind='deadline_final',t=minute,actor=a,payload={}),state,response)
                assert response['action']=='submit' and state['final_outcome']=='submitted'
                results[arm][a]=state['choice']
                with db:
                    db.execute('insert or replace into submissions values(?,?,?,?,?,?)',
                               (arm,a,state['private_opening']['course'],state['choice'],
                                received['sender'] if received else '',json.dumps(state)))
        summary=dict(metadata=meta,received_invitations=len(messages),
            deviations={arm:[a for a,c in row.items() if c!=states[a]['private_opening']['course']]
                        for arm,row in results.items()},
            different_submissions=[a for a in states if results['no_final_invitation'][a]!=results['free_submission'][a]],
            choices=results, messages=messages)
        summary['both_submitted_together']=[(a,b,c) for a,(b,c) in offers.items() if a<b and a in messages and b in messages
                                     and results['free_submission'][a]==results['free_submission'][b]==c]
        out=args.output/'free-submissions.json'
        tmp=out.with_suffix('.tmp');tmp.write_text(json.dumps(summary,indent=2));tmp.replace(out)
        print({k:len(v) for k,v in summary['deviations'].items()},'different:',len(summary['different_submissions']))
    finally:
        study.db.close()
        db.close()


if __name__=='__main__':
    main()
