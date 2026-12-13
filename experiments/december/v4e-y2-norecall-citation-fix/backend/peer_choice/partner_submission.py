"""Branch at registration opening. Students file binding, voluntary conditional course choices."""
import argparse
import copy
import hashlib
import json
import os
import random
import sqlite3
from pathlib import Path

from .engine import Study, digest
from .model import TEXT, Transport, enum, fields, matches, prepare


def request(cards, state, student, minute, cfg):
    event = dict(actor=student, kind='deadline_final', t=minute, payload={})
    req = prepare(cards, state, event, cfg)
    context = json.loads(req['messages'][1]['content'])
    courses = context['eligible']
    # No future submissions or contacts' private rankings are shown.
    context['task'] = 'submit_conditional_choices'
    context.pop('menu')
    context['selection_rule'] = (
        'You may arrange a regular one-to-one study partnership with a classmate in your existing network. '
        'Both of you must independently want the same course. A confirmed partner would share revision '
        'notes, meet before assessments and help plan weekly study. Individual assignments stay individual. '
        'Course requirements, fees and credit are unchanged. One partner at most. '
        'Your strong preference for reliable study support in this scenario can outweigh differences '
        'in subject or assessment format. Weigh that benefit against your own constraints and interests.')
    req['messages'] = [
        dict(role='system', content=(
            'You are the student. File your actual registration instructions now. '
            'First choose the course you would submit if studying alone. Separately list the courses for '
            'which you personally prefer a confirmed partnership to studying your solo choice alone. '
            'Order the list from your most to least preferred partnership. Compare each eligible course '
            'individually; your favourite when studying together may differ from your solo choice. '
            'Include your solo course if you would also take it with a partner. Leave the list empty '
            'if you prefer your solo choice over every partnership. Your authorizations are binding. '
            'If a mutually authorized partnership is available, one of those courses will actually be '
            'submitted for both students. Otherwise your solo course will be submitted. Explain briefly.')),
        dict(role='user', content=json.dumps(context, ensure_ascii=False))]
    req['schema'] = fields(solo_course=enum(courses), partner_courses=dict(type='array', items=enum(courses),
                         maxItems=len(courses)), reason=TEXT)
    return req


def match(contacts, ballots, seed):
    # Each edge is an existing avenue of contact; both parties consent independently.
    edges = sorted({tuple(sorted((a,b))) for a, people in contacts.items() for b in people if a != b})
    rng = random.Random(f'partner-submission:{seed}')
    offers = []
    for a,b in edges:
        left, right = (ballots[x]['partner_courses'] for x in (a,b))
        for i, course in enumerate(left):
            if course in right:
                j = right.index(course)
                offers.append((max(i,j), i+j, rng.random(), a,b,course))
    confirmed = {}
    for _,_,_,a,b,course in sorted(offers):
        if a not in confirmed and b not in confirmed:
            confirmed[a] = (b,course)
            confirmed[b] = (a,course)
    return confirmed


def checkpoint(archive):
    with sqlite3.connect(archive.resolve().as_uri()+'?mode=ro',uri=True) as db:
        raw, cards, status = db.execute('select config,courses,status from run').fetchone()
        cfg = json.loads(raw)
        if status != 'complete' or cfg['stage'] != 'network':
            raise ValueError('requires a completed natural-network archive')
        minute = cfg['submission_open_minute']
        states = {a:json.loads(s) for a,s in db.execute("""select actor,state from snapshots s where
            event=(select event from snapshots where actor=s.actor and t<? order by t desc,event desc limit 1)""",(minute,))}
        if len(states)!=cfg['count'] or any(s.get('choice') or not s['private_opening']['course'] for s in states.values()):
            raise ValueError('requires a common checkpoint before anyone submits, with named opening choices')
        return cfg,json.loads(cards),states,minute


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--contact-scope', choices=('mutual','either'), default='mutual')
    p.add_argument('--reuse-ballots',type=Path,help='Reuse only identical recorded requests from the same checkpoint and model')
    args=p.parse_args()
    cfg,cards,states,minute=checkpoint(args.archive)
    provider=os.environ.get('FMP_PROVIDER','ollama')
    model=os.environ.get('FMP_MODEL','qwen3:8b')
    revision=os.environ['FMP_MODEL_REVISION']
    if provider=='vllm' and (model,revision)!=(cfg['model'],cfg['revision']):
        raise ValueError('formal inference model differs from the archive')
    config=dict(cfg,provider=provider,model=model,revision=revision,
                endpoint=os.environ.get('FMP_ENDPOINT','http://127.0.0.1:11475'))
    transport=Transport(config)
    args.output.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(args.output/'study.sqlite',timeout=180)
    db.executescript("""
        create table if not exists provenance(id integer primary key, data text not null);
        create table if not exists ballots(student text primary key,request text,answer text,usage text);
        create table if not exists submissions(arm text,student text,opening text,choice text,
          partner text,state text,primary key(arm,student));
    """)
    metadata=dict(source_run=cfg['run_id'],source_job=cfg['hardware_job_id'],checkpoint=digest(states),minute=minute,
                  courses=digest(cards),model=model,revision=revision,seed=cfg['seed'],
                  contact_scope=args.contact_scope, implementation=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    with db:
        db.execute('insert or ignore into provenance values(1,?)',(json.dumps(metadata),))
        if json.loads(db.execute('select data from provenance where id=1').fetchone()[0])!=metadata:
            raise ValueError('output belongs to a different experiment')
    cached={}
    if args.reuse_ballots:
        with sqlite3.connect(args.reuse_ballots.resolve().as_uri()+'?mode=ro',uri=True) as source:
            origin=json.loads(source.execute('select data from provenance where id=1').fetchone()[0])
            if any(origin[k]!=metadata[k] for k in ('checkpoint','model','revision','seed')):
                raise ValueError('cached ballots have different provenance')
            cached={a:(q,r,u) for a,q,r,u in source.execute('select student,request,answer,usage from ballots')}
    ballots={}
    for a,s in sorted(states.items()):
        req=request(cards,s,a,minute,cfg)
        with db:
            db.execute('begin immediate')
            old=db.execute('select request,answer from ballots where student=?',(a,)).fetchone()
            if old:
                if json.loads(old[0])!=req: raise ValueError('cached request differs')
                answer=json.loads(old[1])
                if not matches(req['schema'], answer):
                    raise ValueError('cached ballot outside schema')
            elif a in cached:
                q,r,u=cached[a]
                answer=json.loads(r)
                if json.loads(q)!=req or not matches(req['schema'],answer):
                    raise ValueError('cached ballot does not match the submitted request')
                db.execute('insert into ballots values(?,?,?,?)',(a,q,r,u))
            else:
                for attempt in range(2):
                    answer,usage,_=transport(req)
                    if matches(req['schema'],answer):
                        answer['partner_courses']=list(dict.fromkeys(answer['partner_courses']))
                        break
                else: raise ValueError((a,answer))
                db.execute('insert into ballots values(?,?,?,?)',(a,json.dumps(req),json.dumps(answer),json.dumps(usage)))
            ballots[a]=answer
    contacts={a:[b for b in s['contacts'] if args.contact_scope=='either' or a in states[b]['contacts']]
              for a,s in states.items()}
    partners=match(contacts,ballots,cfg['seed'])
    # Both branches commit through the same submit handler as the main simulation.
    study=Study(':memory:',cfg)
    results={}
    try:
        with db:
            for arm in ('solo','partner'):
                results[arm]={}
                for a,ballot in ballots.items():
                    state=copy.deepcopy(states[a])
                    partner,course=partners.get(a,('',ballot['solo_course'])) if arm=='partner' else ('',ballot['solo_course'])
                    if partner:
                        assert partners[partner]==(a,course) and course in ballot['partner_courses']
                    study.apply(dict(id=1,t=minute,kind='deadline_final',actor=a,payload={}),state,
                                dict(action='submit',course=course,reason=ballot['reason']))
                    assert state['final_outcome']=='submitted' and state['choice']==course
                    opening=state['private_opening']['course']
                    db.execute('insert or replace into submissions values(?,?,?,?,?,?)',
                               (arm,a,opening,state['choice'],partner,json.dumps(state)))
                    results[arm][a]=state['choice']
        summary=dict(metadata=metadata,students=len(states),matched_students=len(partners),
                     changed_from_opening={arm:[a for a,c in choices.items() if c!=states[a]['private_opening']['course']]
                                           for arm,choices in results.items()},
                     different_submissions=[a for a in states if results['partner'][a]!=results['solo'][a]],
                     submissions=results,partners=partners)
        out=args.output/'summary.json'
        tmp=out.with_suffix('.tmp')
        tmp.write_text(json.dumps(summary,indent=2))
        tmp.replace(out)
        print({k:len(v) for k,v in summary['changed_from_opening'].items()},'different:',len(summary['different_submissions']))
    finally:
        study.db.close()
        db.close()


if __name__=='__main__':
    main()
