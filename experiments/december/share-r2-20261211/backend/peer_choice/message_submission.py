"""Information-only peer Q&A at registration, with paired final choices and topic isolation."""
import argparse
import copy
import csv
import hashlib
import json
import os
from pathlib import Path
import sqlite3

from .engine import Study, digest
from .message_experiences import ACCOUNTS, TOPICS
from .model import TEXT, Transport, enum, fields, matches, prepare
from .partner_submission import checkpoint


def prompt(task, context, schema, seed):
    return dict(messages=[dict(role='system',content=task),
                          dict(role='user',content=json.dumps(context,ensure_ascii=False))],schema=schema,seed=seed)


def ask_model(db, transport, req):
    cfg=getattr(transport,'cfg',{})
    if cfg.get('temperature',0) or cfg.get('sampling_seed') is not None:
        req=dict(req,sampling={k:cfg.get(k) for k in ('temperature','top_p','sampling_seed')})
    key=digest(req)
    old=db.execute('select answer from calls where hash=?',(key,)).fetchone()
    if old:
        answer = json.loads(old[0])
        if not matches(req['schema'], answer):
            raise ValueError(('cached response outside schema', key))
        return answer,key
    for attempt in range(2):
        answer,usage,_=transport(req)
        if getattr(transport,'cfg',{}).get('temperature',0)>0:
            with db:
                db.execute('create table if not exists sampling_attempts(hash text,attempt integer,valid integer)')
                db.execute('insert into sampling_attempts values(?,?,?)',(key,attempt+1,int(matches(req['schema'],answer))))
        if matches(req['schema'],answer):
            with db:
                db.execute('insert into calls values(?,?,?,?)',(key,json.dumps(req),json.dumps(answer),json.dumps(usage)))
            return answer,key
    raise ValueError(('unusable response',key,answer))


def student_view(cards,s,actor,minute,cfg):
    req=prepare(cards,s,dict(actor=actor,t=minute,kind='deadline_final',payload={}),cfg)
    history=json.loads(req['messages'][1]['content'])
    return dict(student=actor,eligible=history['eligible'],courses=history['courses'],personal_goal=s['goal'],
                profile=history['profile'],available_weekly_hours=history['free_hours'],trust=history['source_trust'],
                earlier_first=s['private_opening']['course'],earlier_alternative=s['private_opening']['alternative'],
                current_questions=s['open_questions'],previously_read=history['evidence'],
                **({'own_estimated_marks_out_of_100':history['own_estimated_marks_out_of_100']}
                   if 'own_estimated_marks_out_of_100' in history else {}))


def replies(actor,question):
    rows=[]
    if question['action']=='ask':
        for course in dict.fromkeys(question['courses']):
            for topic in dict.fromkeys(question['topics']):
                rows.append(dict(id=f'{course}-{topic}',source=f'Past student of {course}',course=course,
                            topic=topic,period='previous offering, personal experience',text=ACCOUNTS[course][topic]))
    return rows


def file_choice(db,transport,study,cfg,minute,actor,state,view,question,messages,arm):
    ids=[m['id'] for m in messages]
    schema=fields(action=enum(['submit']),course=enum(view['eligible']),reason=TEXT,
                  relevant_replies=dict(type='array',maxItems=len(ids),items=enum(ids) if ids else TEXT))
    req=prompt('Register as this student. Compare eligible courses against your own priorities and the '
               'evidence available now. Past experiences are personal and may not carry over. Submit one '
               'course by its ID. Explain the trade-off that matters most. List only reply IDs you used '
               'in your decision, or an empty list. All choices are open.',dict(view,question_I_asked=question,
               newly_read_replies=messages),schema,cfg['seed'])
    answer,key=ask_model(db,transport,req)
    s=copy.deepcopy(state)
    study.apply(dict(id=1,kind='deadline_final',actor=actor,t=minute,payload={}),s,answer)
    if s['final_outcome']!='submitted' or s['choice']!=answer['course']:
        raise ValueError('final submission mismatch')
    with db:
        db.execute('insert or replace into submissions values(?,?,?,?,?,?,?)',
                   (actor,arm,state['private_opening']['course'],s['choice'],key,json.dumps(ids),s['submission_reason']))
    return s['choice']


def verify_and_export(db,folder,seed):
    rows={}
    cols=('student','opening','no_reply','full_reply','calibrated_reply','topics','source_effect','factor_tests')
    for a,arm,opening,course,req_key,ids,_ in db.execute('select * from submissions order by student,arm'):
        q,r=db.execute('select request,answer from calls where hash=?',(req_key,)).fetchone()
        q,r=json.loads(q),json.loads(r)
        ctx=json.loads(q['messages'][1]['content'])
        delivered=ctx['newly_read_replies']
        assert ctx['student']==a and ctx['earlier_first']==opening and r['course']==course and r['action']=='submit'
        assert matches(q['schema'],r) and course in ctx['eligible'] and digest(q)==req_key
        assert [m['id'] for m in delivered]==json.loads(ids) and set(r['relevant_replies'])<=set(json.loads(ids))
        assert all(m['text']==ACCOUNTS[m['course']][m['topic']] for m in delivered)
        row=rows.setdefault(a,dict(student=a,opening=opening,factor_tests={}))
        context={k:v for k,v in ctx.items() if k!='newly_read_replies'}
        if 'context_hash' in row:
            assert row['context_hash']==digest(context)
        row['context_hash']=digest(context)
        if arm in ('no_reply','full_reply'):
            row[arm]=course
            if arm=='no_reply':
                assert not delivered
            else:
                assert delivered==replies(a,ctx['question_I_asked'])
                row['topics']=list(dict.fromkeys(m['topic'] for m in delivered))
        else:
            factor=arm.removeprefix('only_')
            assert {m['topic'] for m in delivered}=={factor}
            row['factor_tests'][factor]=course
    assert db.execute('pragma integrity_check').fetchone()==('ok',)
    # Reproducible service availability, fixed independently of choices and message wording.
    order=sorted(rows,key=lambda a:digest(('peer-qa-availability-v1',seed,a)))
    curve={}
    for slots in (0,10,15,20,25,30):
        available=set(order[:slots])
        changed=[];different=[];from_first=[]
        for a,row in rows.items():
            selected=row['full_reply'] if a in available else row['no_reply']
            if selected!=row['opening']:changed.append(a)
            if selected!=row['no_reply']:different.append(a)
            if row['no_reply']==row['opening'] and selected!=row['opening']:from_first.append(a)
            if slots==20:
                row['calibrated_reply']=selected
                row['source_effect']=selected!=row['no_reply']
        curve[slots]=dict(from_opening=changed,paired_difference=different,new_switches=from_first)
    assert len(rows)==30
    with (folder/'submissions.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore')
        writer.writeheader();writer.writerows(rows[a] for a in sorted(rows))
    return dict(students=len(rows),asked=sum(bool(r['topics']) for r in rows.values()),
                changed_no_reply=curve[0]['from_opening'],availability_order=order,curve=curve,
                single_topic_retests={a:r['factor_tests'] for a,r in rows.items() if r['factor_tests']})


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    cfg,cards,states,minute=checkpoint(args.archive)
    provider=os.getenv('FMP_PROVIDER','ollama');revision=os.environ['FMP_MODEL_REVISION']
    model=os.getenv('FMP_MODEL','qwen3:8b')
    if provider=='vllm' and (model,revision)!=(cfg['model'],cfg['revision']):
        raise ValueError('formal model differs from archive')
    transport=Transport(dict(cfg,provider=provider,model=model,revision=revision,
                             endpoint=os.getenv('FMP_ENDPOINT','http://127.0.0.1:11475')))
    args.output.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(args.output/'study.sqlite',timeout=180)
    db.executescript('''create table if not exists run(id integer primary key,data text);
        create table if not exists calls(hash text primary key,request text,answer text,usage text);
        create table if not exists submissions(student text,arm text,opening text,course text,call text,
        read_ids text,reason text,primary key(student,arm));''')
    meta=dict(source_job=cfg['hardware_job_id'],model=model,revision=revision,checkpoint=digest(states),
              seed=cfg['seed'],course_cards=digest(cards),message_bank=digest(ACCOUNTS),minute=minute,
              implementation=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),primary_available=20)
    with db:
        db.execute('insert or ignore into run values(1,?)',(json.dumps(meta),))
        if json.loads(db.execute('select data from run').fetchone()[0])!=meta:
            raise ValueError('output belongs to a different run')
    study=Study(':memory:',cfg)
    try:
        for a,state in sorted(states.items()):
            view=student_view(cards,state,a,minute,cfg)
            req=prompt('Before registering you may ask past students about one or two eligible courses. '
                       'Which personal experiences, if any, would help you resolve your own trade-off? '
                       'Ask a concrete question and choose up to two topics and courses, or skip the exchange.',
                       dict(view,available_topics=TOPICS),dict(oneOf=[fields(action=enum(['skip'])),
                       fields(action=enum(['ask']),question=TEXT,courses=dict(type='array',items=enum(view['eligible']),
                       minItems=1,maxItems=2),topics=dict(type='array',items=enum(TOPICS),minItems=1,maxItems=2))]),cfg['seed'])
            question,_=ask_model(db,transport,req)
            msgs=replies(a,question)
            def choose(arm,shown):
                return file_choice(db,transport,study,cfg,minute,a,state,view,question,shown,arm)
            without=choose('no_reply',[])
            with_replies=choose('full_reply',msgs)
            if with_replies!=without:
                for topic in dict.fromkeys(m['topic'] for m in msgs):
                    choose('only_'+topic,[m for m in msgs if m['topic']==topic])
        summary=verify_and_export(db,args.output,cfg['seed'])
        summary['config']=meta
        out=args.output/'summary.json';tmp=out.with_suffix('.tmp');tmp.write_text(json.dumps(summary,indent=2));tmp.replace(out)
        print({k:(len(v['paired_difference']),len(v['new_switches'])) for k,v in summary['curve'].items()})
    finally:
        study.db.close();db.close()


if __name__=='__main__':main()
