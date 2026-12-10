"""Paired feedback-timing pilot on the archived SAT profile-v2 network."""
import argparse
import hashlib
import json
import os
import re
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from backend.peer_choice.engine import Study, annotation, digest, encode
from backend.peer_choice.model import Transport, enum, fields, matches

BASE = 'b9bbb0334371f4be0e9ea60e6e02412c6bd98f1d'
TEXTS = {
    'neutral': 'In C02 I got written feedback on my first design exercise. I kept those comments with my notes for that exercise.',
    'timely': 'In C02 I got written feedback on my first design exercise. I received those comments before starting the next design exercise.',
}
LEVELS = ['likely_in_time', 'uncertain', 'likely_too_late']
QUESTION = 'Would written feedback on one C02 exercise arrive before you start the next?'
NEXT = "select id,t,kind,actor,payload from queue where done=0 order by t,(kind='deadline'),id limit 1"


def write(path, obj):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2))
    tmp.replace(path)


def readonly(path):
    return sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)


def prepare(archive, out):
    out.mkdir(parents=True, exist_ok=True)
    source = readonly(archive)
    cfg = json.loads(source.execute('select config from run').fetchone()[0])
    assert cfg['appraisal_code_commit'] == BASE and cfg['profile_version'] == 2 and cfg['budget'] == 10
    assert cfg['run_id'] == 'natural30-profiles2-budget10-s42-sat3090'
    checkpoint = out / 'prefix.sqlite'
    if checkpoint.exists():
        raise FileExistsError(checkpoint)
    study = Study(checkpoint, cfg)
    study.initialize()
    calls = {h: (json.loads(r), json.loads(u), sec) for h,r,u,sec in source.execute(
        'select context_hash,response,usage,seconds from calls')}
    def replay(req):
        return calls[digest(req)]

    # First private, one-recipient C02 account beginning "I found", read by an
    # undecided student who already named C02 among their opening two options.
    with ThreadPoolExecutor(2) as pool:
        while row := study.db.execute(NEXT).fetchone():
            if row['kind'] == 'read':
                mid = json.loads(row['payload'])['message']
                state = study.state(row['actor'])
                sender, payload = study.db.execute('select actor,payload from queue where id=?',(mid,)).fetchone()
                msg = json.loads(payload)
                opening = state['private_opening']
                if (mid in state['inbox'] and not state.get('choice') and sender
                        and msg['channel'] == 'direct' and msg['audience'] == [row['actor']]
                        and msg['course'] == 'C02' and msg['text'].startswith('I found ')
                        and 'C02' in (opening['course'], opening['alternative'])):
                    break
            study.step_batch(replay, pool)
        else:
            raise RuntimeError('No qualifying read')
    # Compare every replayed decision and snapshot with its archived counterpart.
    study.db.execute('attach database ? as original',(archive.resolve().as_uri()+'?mode=ro',))
    for query in (
        'select event,actor,t,state,ranking from snapshots except select event,actor,t,state,ranking from original.snapshots',
        'select event,context_hash,response from calls except select event,context_hash,response from original.calls',
        'select id,t,kind,actor,payload,parent from queue except select id,t,kind,actor,payload,parent from original.queue',
    ):
        if study.db.execute(query).fetchone():
            raise ValueError('Prefix differs from archived network')
    manifest = dict(base=BASE, actor=row['actor'], event=row['id'], minute=row['t'], message=mid,
                    sender=sender, original=msg['text'], alternatives=TEXTS, goal=state['goal'],
                    opening=opening, leaning=state['personal_leaning'], budget_used=state.get('discretionary',0),
                    prefix_calls=study.db.execute('select count(*) from calls').fetchone()[0])
    study.db.close()
    source.close()
    manifest['checkpoint_sha256'] = hashlib.sha256(checkpoint.read_bytes()).hexdigest()
    write(out/'pilot.json', manifest)
    print(json.dumps(manifest,ensure_ascii=False), flush=True)


def judgement(state, model, seed, source=None, previous=None):
    evidence = {str(key): item['text'] for key,item in state['seen'].items()}
    ctx = dict(task='feedback_review',goal=state['goal'], opening=state['private_opening'],
               current_leaning=state['personal_leaning'], question=QUESTION, read_material=evidence,
               latest_source=source, previous_judgement=previous)
    schema = fields(judgement=enum(LEVELS), reason=dict(type='string',maxLength=200),
                    sources=dict(type='array',items=enum(list(evidence) or ['unused']),maxItems=min(3,len(evidence))))
    prompt = ('Answer as this student, using only the materials you have actually read. '
              'Distinguish written comments from their timing. Cite IDs of relevant materials; '
              'an empty list is allowed. A single experience need not generalise.')
    req = dict(messages=[dict(role='system',content=prompt),dict(role='user',content=encode(ctx))],
               schema=schema,seed=seed)
    response, usage, _ = model(req)
    if not matches(schema,response) or usage.get('finish_reason')=='length':
        raise RuntimeError(f'Invalid feedback review: {response}')
    return response, dict(request=req,response=response,finish_reason=usage.get('finish_reason'))


class Branch(Study):
    def one(self,event):
        state, req = super().one(event)
        if req and event['actor']==self.plan['actor']:
            ctx = json.loads(req['messages'][1]['content'])
            ctx['own_feedback_timing_judgement'] = state.get('feedback_review', self.before)
            req['messages'][1]['content'] = json.dumps(ctx,ensure_ascii=False)
        return state, req

    def apply(self,e,s,r,appraisal=None):
        target = e['actor']==self.plan['actor']
        if e['id']==self.plan['event']:
            mid = self.plan['message']
            msg = json.loads(self.db.execute('select payload from queue where id=?',(mid,)).fetchone()[0])
            text = self.plan['alternatives'][self.variant]
            msg.update(annotation(text,self.cards,{}),text=text)
            self.db.execute('update queue set payload=? where id=?',(encode(msg),mid))
        super().apply(e,s,r,appraisal)
        if target and not s.get('choice') and e['kind'] in ('read','document_read'):
            source = str(e['payload']['message']) if e['kind']=='read' else 'handbook-'+e['payload']['course']
            item = s['seen'].get(source,{})
            if item.get('course')=='C02' and item.get('read')==e['t']:
                review, record = judgement(s,self.live,self.cfg['seed'],source,s.get('feedback_review',self.before))
                s['feedback_review'] = review
                self.reviews.append(dict(event=e['id'],source=source,**record))


def run(folder, archive, output, arms=('neutral','neutral_repeat','timely')):
    plan = json.loads((folder/'pilot.json').read_text())
    prefix = folder/'prefix.sqlite'
    assert hashlib.sha256(prefix.read_bytes()).hexdigest()==plan['checkpoint_sha256']
    src = readonly(prefix)
    cfg = json.loads(src.execute('select config from run').fetchone()[0])
    assert os.environ['FMP_MODEL_REVISION']==cfg['revision']
    live = Transport(dict(cfg,endpoint=os.environ['FMP_ENDPOINT']))
    archived = readonly(archive)
    cache = {h:(json.loads(r),json.loads(u),sec) for h,r,u,sec in archived.execute(
        'select context_hash,response,usage,seconds from calls')}
    archived.close()
    output.mkdir(parents=True,exist_ok=False)
    seed_state = Study(prefix,cfg)
    before, record = judgement(seed_state.state(plan['actor']),live,cfg['seed'])
    seed_state.db.close()
    write(output/'before.json',record)
    results = {}
    for arm in arms:
        dbfile = output/(arm+'.sqlite')
        branch = Branch(dbfile,cfg)
        src.backup(branch.db)
        branch.cards = json.loads(branch.db.execute('select courses from run').fetchone()[0])
        branch.plan,branch.before,branch.live = plan,before,live
        branch.reviews = []
        branch.variant = 'timely' if arm=='timely' else 'neutral'
        def infer(req):
            # Couple identical background requests to the archived response. All
            # focal decisions, including the A/A repeat, use independent calls.
            actor = json.loads(req['messages'][1]['content'])['student']
            if actor!=plan['actor'] and digest(req) in cache:
                return cache[digest(req)]
            return live(req)
        with ThreadPoolExecutor(2) as pool:
            while not branch.state(plan['actor']).get('choice'):
                if not branch.step_batch(infer,pool):
                    raise RuntimeError('No submission')
        choice_event,minute,raw,usage = branch.db.execute(
            """select q.id,q.t,c.response,c.usage from calls c join queue q on q.id=c.event
               where q.actor=? and json_extract(c.response,'$.action')='submit' and
               exists(select 1 from snapshots s where s.actor=q.actor and s.event=q.id and json_extract(s.state,'$.choice') is not null)
               order by q.t,q.id limit 1""",(plan['actor'],)).fetchone()
        subctx = json.loads(json.loads(usage)['request_context']['messages'][1]['content'])
        state = branch.state(plan['actor'])
        assert subctx['own_feedback_timing_judgement']==state['feedback_review']
        assert subctx['evidence'][str(plan['message'])]['text']==plan['alternatives'][branch.variant]
        assert branch.reviews[0]['event']==plan['event']
        app = branch.db.execute("""select q.id,c.response,s.state from queue q join calls c on c.event=q.id
            join snapshots s on s.event=q.id and s.actor=q.actor where q.kind='appraise'
            and q.actor=? and json_extract(q.payload,'$.source')=? order by q.id limit 1""",
            (plan['actor'],str(plan['message']))).fetchone()
        result = dict(before=before, reviews=branch.reviews, appraisal_event=app[0] if app else None,
                      post_appraisal_leaning=json.loads(app[2])['personal_leaning'] if app else None,
                      submission=json.loads(raw), minute=minute,event=choice_event,
                      submission_judgement=subctx['own_feedback_timing_judgement'])
        assert branch.db.execute('pragma integrity_check').fetchone()[0]=='ok'
        write(output/(arm+'.json'),result)
        results[arm] = result
        print(arm,result['submission'],minute,flush=True)
        branch.db.close()
    src.close()
    write(output/'results.json',dict(plan=plan,arms=results,job=os.getenv('SLURM_JOB_ID')))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['prepare','run'])
    parser.add_argument('archive',type=Path)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    if args.action=='prepare':
        prepare(args.archive,args.folder)
    else:
        run(args.folder,args.archive,args.output)
