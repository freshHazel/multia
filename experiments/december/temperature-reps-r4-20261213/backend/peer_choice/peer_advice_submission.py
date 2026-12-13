"""A student asks for tailored, source-grounded advice; only the student's own final answer registers."""
import argparse
import copy
import csv
import hashlib
import json
import os
import random
from pathlib import Path
import sqlite3

from .engine import Study, digest
from .message_experiences import ACCOUNTS, TOPICS
from .message_panel import materials
from .message_submission import ask_model, prompt, student_view
from .model import TEXT, Transport, enum, fields, matches
from .partner_submission import checkpoint


BRIEF = dict(TEXT,maxLength=180)
REPLY = dict(TEXT,maxLength=420)


def advice_checkpoint(archive):
    with sqlite3.connect(archive.resolve().as_uri()+'?mode=ro',uri=True) as db:
        raw,cards,status=db.execute('select config,courses,status from run').fetchone()
        cfg=json.loads(raw)
        if cfg.get('submission_open_minute') is not None:
            cfg,cards,states,minute=checkpoint(archive)
            return cfg,cards,states,dict.fromkeys(states,minute)
        if status!='complete' or cfg.get('profile_version')!=2:
            raise ValueError('Expected a completed v2 archive without a common registration window')
        states={};minutes={}
        # v2 allowed registration throughout. Use the last persisted private state
        # before each original registration, never the answer to that registration.
        for actor,minute,previous in db.execute("""
            select q.actor,q.t,(select p.state from snapshots p where p.actor=q.actor
                and p.rowid<s.rowid order by p.rowid desc limit 1)
            from calls c join queue q on q.id=c.event
            join snapshots s on s.event=q.id and s.actor=q.actor
            where json_extract(c.response,'$.action')='submit'
              and json_extract(s.state,'$.final_outcome')='submitted'
        """):
            state=json.loads(previous)
            if actor in states or state.get('choice') or not state['private_opening']['course']:
                raise ValueError(f'Invalid pre-submission snapshot for {actor}')
            states[actor]=state
            minutes[actor]=minute
        if len(states)!=cfg['count']:
            raise ValueError('Missing pre-submission snapshots')
        return cfg,json.loads(cards),states,minutes


def run(archive,folder,reply_slots=None,temperature=0.,top_p=1.,sampling_seed=None):
    from .sampling import settings
    params=settings(temperature,top_p,sampling_seed)
    cfg,cards,states,minutes=advice_checkpoint(archive)
    provider=os.getenv('FMP_PROVIDER','ollama');model=os.getenv('FMP_MODEL','qwen3:8b')
    revision=os.environ['FMP_MODEL_REVISION']
    if provider=='vllm' and (model,revision)!=(cfg['model'],cfg['revision']):raise ValueError('formal model differs')
    model_call=Transport(cfg | dict(params,model=model,revision=revision,provider=provider,compact_advice_json=True,
                              endpoint=os.getenv('FMP_ENDPOINT','http://127.0.0.1:11475')))
    folder.mkdir(exist_ok=True,parents=True)
    db=sqlite3.connect(folder/'study.sqlite')
    db.executescript('''create table if not exists calls(hash text primary key,request text,answer text,usage text);
        create table if not exists run(id integer primary key,data text);create table if not exists submissions(
        student text,arm text,opening text,course text,call text,primary key(student,arm));''')
    meta=dict(source=cfg['hardware_job_id'],checkpoint=digest(states),materials=digest(ACCOUNTS),model=model,
              revision=revision,code=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    if cfg.get('academic_year'):
        if len(states)!=30 or any(s['profile']['academic_stage']!=cfg['academic_year'] for s in states.values()):
            raise ValueError('Archive does not match the requested academic year')
        meta['academic_year']=cfg['academic_year']
    meta.update(params)
    eligible_for_reply=set(states)
    if reply_slots is not None:
        if cfg.get('academic_year') not in (2,3) or not 0 <= reply_slots <= len(states):
            raise ValueError('Invalid year or reply capacity')
        draw_seed=f"senior-replies-v1:{cfg['seed']}:year{cfg['academic_year']}"
        if cfg.get('cohort') in ('year2', 'year3'):
            draw_seed=f"senior-replies-paired-years-v1:{cfg['seed']}"
        eligible_for_reply=set(random.Random(draw_seed).sample(sorted(states),reply_slots))
        meta.update(reply_slots=reply_slots,draw_seed=draw_seed,selected=sorted(eligible_for_reply))
    with db:
        db.execute('insert or ignore into run values(1,?)',(json.dumps(meta),))
        if json.loads(db.execute('select data from run').fetchone()[0])!=meta:raise ValueError('incompatible run')
    seed=cfg['seed'];results={}
    engine=Study(':memory:',dict(cfg,submission_evidence=False))  # This separate registration has its own advice evidence protocol.
    try:
        for a,s in sorted(states.items()):
            t=minutes[a]
            view=student_view(cards,s,a,t,cfg)
            plan_q=prompt('Before hearing from anyone, identify a concrete trade-off in your course choice. '
                'You may ask a senior student for advice, or decline. If asking, name the topics on which '
                'you would actually act, and state in your own words what evidence could favour either option. '
                'The senior does not know your private initial choice.',dict(view,available_topics=TOPICS),
                dict(oneOf=[fields(action=enum(['decline'])),fields(action=enum(['ask']),question=BRIEF,
                personal_tradeoff=BRIEF,topics=dict(type='array',minItems=1,maxItems=2,items=enum(TOPICS)))]),seed)
            plan,_=ask_model(db,model_call,plan_q)
            advice=None;excerpts=[]
            if plan['action']=='ask' and a in eligible_for_reply:
                notes=materials(view['eligible'],list(dict.fromkeys(plan['topics'])))
                bank={m['id']:m for m in notes}
                advisor_q=prompt('You are a senior student responding to a classmate who asked for personal advice. '
                    'Read their own priorities and the supplied firsthand accounts. Compare the courses on the '
                    'specific trade-off. You may endorse a course or say the evidence is inconclusive. Support '
                    'your opinion only with listed accounts, identify useful excerpts, and distinguish what a '
                    'past student experienced from what is guaranteed this year. Answer in at most three short sentences.',
                    dict(question=plan['question'],tradeoff=plan['personal_tradeoff'],goal=view['personal_goal'],
                    interests=view['profile']['interests'],weekly_hours=view['available_weekly_hours'],
                    courses=view['courses'],eligible=view['eligible'],volunteered_accounts=notes),
                    fields(excerpts=dict(type='array',minItems=1,maxItems=4,items=enum(bank)),reply=REPLY),seed)
                answer,_=ask_model(db,model_call,advisor_q)
                excerpts=[bank[k] for k in dict.fromkeys(answer['excerpts'])]
                advice=answer['reply']
            row=dict(opening=s['private_opening']['course'],topics=plan.get('topics',[]))
            if reply_slots is not None:
                row.update(selected=a in eligible_for_reply,asked=plan['action']=='ask',received_reply=advice is not None)
            fixed=dict(view,my_question_and_criteria=plan,original_tradeoff=s['private_opening']['tradeoff'])
            for arm,shown,note in [('no_reply',[],None),('excerpts',excerpts,None),('advice',excerpts,advice)]:
                evidence=dict(past_student_accounts=shown,senior_students_reply=note)
                review_q=prompt('Privately compare your earlier options against your own stated priorities. '
                    'Weigh the source and personal relevance of what is available. Explain what favours the '
                    'original option and what favours a different option. Point out any uncertainty. '
                    'This is a private assessment; you will submit separately.',dict(fixed,**evidence),
                    fields(case_for_original=BRIEF,case_for_alternative=BRIEF,judgment=BRIEF),seed)
                review,_=ask_model(db,model_call,review_q)
                q=prompt('Register now. Make your own final choice from all eligible courses using the evidence '
                    'and your own assessment. Your original ballot was provisional. Enter the ID you personally '
                    'want to submit. No course is prefilled. Explain why the decisive consideration matters.',
                    dict(fixed,**evidence,my_private_assessment=review),fields(action=enum(['submit']),
                    course=enum(view['eligible']),reason=REPLY),seed)
                decision,key=ask_model(db,model_call,q)
                state=copy.deepcopy(s);engine.apply(dict(id=1,t=t,kind='deadline_final',actor=a,payload={}),state,decision)
                assert state['choice']==decision['course'] and state['final_outcome']=='submitted'
                with db:
                    db.execute('insert or replace into submissions values(?,?,?,?,?)',(a,arm,row['opening'],state['choice'],key))
                row[arm]=state['choice']
            results[a]=row
        assert len(results)==30 and db.execute('pragma integrity_check').fetchone()==('ok',)
        with (folder/'submissions.csv').open('w',encoding='utf-8-sig',newline='') as f:
            cols=['student','opening','topics','no_reply','excerpts','advice']
            if reply_slots is not None:cols.extend(['selected','asked','received_reply'])
            w=csv.DictWriter(f,fieldnames=cols)
            w.writeheader();w.writerows(dict(student=a,**r) for a,r in results.items())
        summary={arm:dict(from_opening=[a for a,r in results.items() if r['opening']!=r[arm]],
                     paired_difference=[a for a,r in results.items() if r['no_reply']!=r[arm]],
                     new_switches=[a for a,r in results.items() if r['no_reply']==r['opening']!=r[arm]])
                 for arm in ('no_reply','excerpts','advice')}
        out=folder/'summary.json';tmp=out.with_suffix('.tmp')
        tmp.write_text(json.dumps(dict(config=meta,counts=summary),indent=2));tmp.replace(out)
        if cfg.get('academic_year'):
            answers=[]
            for actor,arm,raw_q,raw_r in db.execute('select student,arm,request,answer from submissions join calls on hash=call order by student,arm').fetchall():
                context=json.loads(json.loads(raw_q)['messages'][1]['content'])
                context['submitted_decision']=json.loads(raw_r)
                check=prompt('Your course submission has been recorded. At the moment you submitted, did you still '
                             'have an unanswered course-choice question that mattered to you? Select none if no '
                             'such question remained. Otherwise state one in your own words.',context,
                             dict(oneOf=[fields(status=enum(['none'])),fields(status=enum(['unresolved']),question=BRIEF)]),seed)
                answer,key=ask_model(db,model_call,check)
                answers.append(dict(student=actor,arm=arm,course=context['submitted_decision']['course'],call=key,**answer))
            out=folder/'remaining-questions.json'
            tmp=out.with_suffix('.tmp')
            tmp.write_text(json.dumps(answers,indent=2));tmp.replace(out)
        print({arm:[len(v) for v in row.values()] for arm,row in summary.items()})
    finally:
        engine.db.close();db.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--reply-slots',type=int)
    from .sampling import arguments
    arguments(parser)
    args=parser.parse_args()
    run(args.archive,args.output,args.reply_slots,args.temperature,args.top_p,args.sampling_seed)
