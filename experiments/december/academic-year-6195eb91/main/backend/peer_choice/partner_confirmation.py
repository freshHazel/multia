"""Final editable registration after reciprocal study authorizations and invitations."""
import argparse
import copy
import json
import os
import sqlite3
from pathlib import Path

from .engine import Study, digest
from .model import TEXT, Transport, enum, fields
from .partner_decision import decide
from .partner_submission import checkpoint


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    cfg,cards,states,minute=checkpoint(args.archive)
    db=sqlite3.connect(args.output/'study.sqlite',timeout=180)
    meta=json.loads(db.execute('select data from provenance where id=1').fetchone()[0])
    if meta['checkpoint']!=digest(states) or meta['revision']!=os.environ['FMP_MODEL_REVISION']:
        raise ValueError('checkpoint or model version differs')
    ballots={a:json.loads(r) for a,r in db.execute('select student,answer from ballots')}
    discussion=json.loads((args.output/'free-submissions.json').read_text())
    incoming=discussion['messages']
    pairs={a:(b,c) for a,b,c in db.execute("select student,partner,choice from submissions where arm='partner' and partner!=''")}
    transport=Transport(dict(cfg,model=meta['model'],provider=os.environ.get('FMP_PROVIDER','ollama'),
                             endpoint=os.environ.get('FMP_ENDPOINT','http://127.0.0.1:11475')))
    study=Study(':memory:',cfg)
    results={}
    try:
        for arm in ('solo_confirmation','partner_confirmation'):
            results[arm]={}
            for a,s in sorted(states.items()):
                b,paired=pairs.get(a,('',''))
                agreed=bool(arm=='partner_confirmation' and b and a in incoming and b in incoming
                            and incoming[a]['sender']==b and incoming[b]['sender']==a
                            and incoming[a]['course']==incoming[b]['course']==paired)
                # Same editable form in both arms. Display only a plan that this student authorized.
                plan=paired if agreed else ballots[a]['solo_course']
                if agreed:
                    assert plan in ballots[a]['partner_courses'] and plan in ballots[b]['partner_courses']
                q,=db.execute('select request from ballots where student=?',(a,)).fetchone()
                previous=json.loads(json.loads(q)['messages'][1]['content'])
                ctx=dict(student=a,task='confirm_registration',eligible=previous['eligible'],
                         courses=previous['courses'],goal=s['goal'],available_hours=s['situation']['available_hours'],
                         my_signed_instructions=ballots[a],course_on_my_registration_form=plan,
                         basis='Our reciprocal course authorization and exchanged invitations' if agreed else 'My individual registration instruction',
                         received_message=incoming[a] if agreed else None, own_sent_message=incoming[b] if agreed else None)
                req=dict(seed=cfg['seed'],messages=[dict(role='system',content=(
                    'This is the final editable registration form. The course displayed comes from your own '
                    'previously filed instructions and the outcome of the study arrangements. You may personally '
                    'confirm it or replace it with any other eligible course. Every option remains open. '
                    'Review the form and submit the ID of the course you actually choose. Only your returned '
                    'course is registered. Explain your decision briefly.')),dict(role='user',content=json.dumps(ctx))],
                    schema=fields(action=enum(['submit']),course=enum(ctx['eligible']),reason=TEXT))
                response=decide(db,transport,a,req)
                state=copy.deepcopy(s)
                study.apply(dict(id=1,kind='deadline_final',actor=a,t=minute,payload={}),state,response)
                assert state['choice']==response['course'] and state['final_outcome']=='submitted'
                with db:
                    db.execute('insert or replace into submissions values(?,?,?,?,?,?)',(arm,a,s['private_opening']['course'],
                               state['choice'],b if agreed else '',json.dumps(state)))
                results[arm][a]=state['choice']
        out=args.output/'confirmed-submissions.json'
        tmp=out.with_suffix('.tmp')
        summary=dict(metadata=meta,choices=results,changed_from_opening={
                  arm:[a for a,c in row.items() if c!=states[a]['private_opening']['course']] for arm,row in results.items()},
                  different_submissions=[a for a in states if results['solo_confirmation'][a]!=results['partner_confirmation'][a]])
        tmp.write_text(json.dumps(summary,indent=2));tmp.replace(out)
        print({k:len(v) for k,v in summary['changed_from_opening'].items()},'different:',len(summary['different_submissions']))
    finally:
        study.db.close()
        db.close()


if __name__=='__main__':
    main()
