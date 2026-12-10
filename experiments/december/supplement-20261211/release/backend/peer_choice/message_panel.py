"""Paired two-course comparison, with all-topic and single-topic messages at identical blank submission forms."""
import argparse
import copy
import csv
import hashlib
import json
import os
import sqlite3
from pathlib import Path

from .engine import Study, digest
from .message_experiences import ACCOUNTS, TOPICS
from .message_submission import ask_model, prompt
from .model import TEXT, Transport, enum, fields, prepare
from .partner_submission import checkpoint


def materials(courses, topics):
    return [dict(id=f'{cid}-{topic}',course=cid,speaker=f'Past student of {cid}',topic=topic,
                 text=ACCOUNTS[cid][topic]) for topic in topics for cid in courses]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    cfg,cards,states,t=checkpoint(args.archive)
    model=os.getenv('FMP_MODEL','qwen3:8b');rev=os.environ['FMP_MODEL_REVISION']
    provider=os.getenv('FMP_PROVIDER','ollama')
    if provider=='vllm' and (model,rev)!=(cfg['model'],cfg['revision']):raise ValueError('different formal model')
    transport=Transport(dict(cfg,provider=provider,model=model,revision=rev,endpoint=os.getenv('FMP_ENDPOINT','http://127.0.0.1:11475')))
    args.output.mkdir(exist_ok=True,parents=True)
    db=sqlite3.connect(args.output/'study.sqlite')
    db.executescript('''create table if not exists calls(hash text primary key,request text,answer text,usage text);
    create table if not exists run(id integer primary key,data text);create table if not exists
    submissions(student text,arm text,opening text,course text,call text,primary key(student,arm));''')
    meta=dict(source=cfg['hardware_job_id'],checkpoint=digest(states),materials=digest(ACCOUNTS),
              model=model,revision=rev,code=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    with db:
        db.execute('insert or ignore into run values(1,?)',(json.dumps(meta),))
        assert json.loads(db.execute('select data from run').fetchone()[0])==meta
    engine=Study(':memory:',cfg)
    results={}
    try:
        for student,s in sorted(states.items()):
            base=prepare(cards,s,dict(actor=student,t=t,kind='deadline_final',payload={}),cfg)
            old=json.loads(base['messages'][1]['content'])
            opening=s['private_opening']
            pair=[cid for cid in (opening['course'],opening['alternative']) if cid in old['eligible']]
            assert len(set(pair))==2
            context=dict(student=student,earlier_private_ballot=opening,
                personal_goal=s['goal'],profile=old['profile'],available_hours=old['free_hours'],
                eligible=old['eligible'],courses=old['courses'],own_existing_evidence=old['evidence'],
                trust=old['source_trust'],previous_comparison=s.get('current_comparison'),
                current_leaning=s.get('personal_leaning'),registration='Free choice of one eligible course.')
            choices={}
            for arm,topics in [('no_messages',()),('all_topics',tuple(TOPICS)),*[(k,(k,)) for k in TOPICS]]:
                msgs=materials(pair,topics)
                ids=[m['id'] for m in msgs]
                # Keep even the output schema fixed: a citation is validated against actual displayed messages below.
                schema=fields(action=enum(['submit']),course=enum(old['eligible']),reason=TEXT,
                              message_ids=dict(type='array',items=TEXT,maxItems=3))
                req=prompt('File your final course selection. Compare the eligible courses for yourself, using only '
                    'what you know. The earlier ballot was provisional. Any new messages are individual accounts '
                    'from the preceding year and can be believed, doubted or ignored. Return your own course ID '
                    'and the concrete trade-off. If a new message matters, copy its ID from the message list, '
                    'otherwise return an empty list. No course has been selected on the form.',
                    dict(context,new_messages=msgs),schema,cfg['seed'])
                response,key=ask_model(db,transport,req)
                state=copy.deepcopy(s)
                engine.apply(dict(id=1,kind='deadline_final',actor=student,t=t,payload={}),state,response)
                assert state['final_outcome']=='submitted' and response['course']==state['choice']
                with db:
                    db.execute('insert or replace into submissions values(?,?,?,?,?)',
                        (student,arm,opening['course'],state['choice'],key))
                choices[arm]=state['choice']
            results[student]=dict(opening=opening['course'],**choices)
        with (args.output/'submissions.csv').open('w',encoding='utf-8-sig',newline='') as file:
            writer=csv.DictWriter(file,fieldnames=['student','opening','no_messages','all_topics',*TOPICS])
            writer.writeheader();writer.writerows(dict(student=a,**v) for a,v in results.items())
        summary={}
        for arm in ('no_messages','all_topics',*TOPICS):
            summary[arm]=dict(from_opening=[a for a,v in results.items() if v['opening']!=v[arm]],
                paired_difference=[a for a,v in results.items() if v['no_messages']!=v[arm]],
                new_switches=[a for a,v in results.items() if v['no_messages']==v['opening'] and v['opening']!=v[arm]])
        # A malformed citation does not turn an actual submitted choice into a different choice.
        bad=[]
        for a,arm,q,r in db.execute('select student,arm,request,answer from submissions join calls on call=hash'):
            seen={m['id'] for m in json.loads(json.loads(q)['messages'][1]['content'])['new_messages']}
            if not set(json.loads(r)['message_ids'])<=seen:bad.append([a,arm])
        assert len(results)==30 and db.execute('pragma integrity_check').fetchone()==('ok',)
        out=args.output/'summary.json';tmp=out.with_suffix('.tmp')
        tmp.write_text(json.dumps(dict(config=meta,results=summary,unverified_citations=bad),indent=2));tmp.replace(out)
        print({arm:(len(v['from_opening']),len(v['paired_difference']),len(v['new_switches'])) for arm,v in summary.items()})
    finally:
        engine.db.close();db.close()


if __name__=='__main__':main()
