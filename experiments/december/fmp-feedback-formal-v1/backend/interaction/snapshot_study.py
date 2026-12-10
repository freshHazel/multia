"""Frozen recipient exposures and measurement checks, without simulating other agents."""
import argparse
import json
import os
from pathlib import Path

from . import student_view
from .inference import infer
from .verify import verify
from .runtime import encode
from .peer import VERSION

SURVEY = [
    ('A','Project 60%, exam 40%; historical mean 68.'),
    ('B','Group project 50%, individual assignment 50%; historical mean 72.'),
    ('C','Individual report 60%, classroom presentation 40%; historical mean 68.')]
COMMENTS = [
    'A: The project is valuable but difficult and time-consuming.', 'A: The teacher explains well and is willing to guide students.',
    'B: It is not too difficult but the teaching is ordinary.', 'B: Group work is troublesome and depends on teammates.',
    'C: The workload is modest but presentation demands are high.', 'C: Teaching is ordinary and the content theoretical.']
ARMS = dict(no_exposure=None, choice_only='I am considering Data Practice.',
            choice_plus_reason='I am considering Data Practice because I want experience with practical data projects.',
            neutral_message='I went for a short walk after class and spent the rest of the afternoon at home.')


def study(source, folder, mode):
    verify(source)
    d=json.loads(source.read_text()); cfg=d['config']
    if cfg['task_contract_revision']!=5 or cfg['model']!=os.environ['FMP_MODEL'] or cfg['revision']!=os.environ['FMP_MODEL_REVISION']:
        raise ValueError('Snapshot and deployed model must match R5')
    states={s['actor']:s['state'] for s in d['snapshots'] if s['t']==0}
    ids=sorted(states)
    actors=ids if mode=='calibrate' else [ids[1]]
    folder.mkdir(parents=True,exist_ok=True)
    for aid in actors:
        view=student_view.build(aid,states[aid],d['courses'],0,'snapshot',None,False)
        variants=['original','neutral','rotated','survey_before','survey_after'] if mode=='calibrate' else list(ARMS)
        for variant in variants:
            path=folder/(aid+'-'+variant+'.json')
            if path.exists():
                old=json.loads(path.read_text())
                if old['source_hash']!=d['payload_sha256']:raise ValueError('Snapshot identity changed')
                continue
            cards=[dict(c) for c in view['courses'] if c['id'] in view['eligible']]
            ctx=dict(snapshot_judgement=True,student=aid,state=dict(goal=states[aid]['goal'],free_hours=states[aid]['free_hours'],profile=states[aid]['profile']),
                     courses=cards,eligible=[c['id'] for c in cards],handbooks_available=False)
            if variant in ('neutral','rotated'):
                names=[c['name'] for c in cards]
                for i,c in enumerate(cards):c['name']=('Option '+str(i+1)) if variant=='neutral' else names[(i+1)%len(cards)]
            if variant.startswith('survey'):
                ctx.update(courses=[dict(id=k,description=v) for k,v in SURVEY],eligible=['A','B','C'])
                if variant=='survey_after':
                    ctx.update(discussion=COMMENTS,previous_response=json.loads((folder/(aid+'-survey_before.json')).read_text())['response'])
            if mode=='exposure':
                ctx.update(state=view['state'],sender=ids[0])
                if ARMS[variant]:ctx['received_message']=ARMS[variant]
            for attempt in range(3):
                ans,usage,seconds=infer(ctx,'',cfg)
                order=ans.get('order',[])
                valid=isinstance(order,list) and sorted(order)==sorted(ctx['eligible']) and bool(ans.get('reason'))
                record=dict(source_hash=d['payload_sha256'],opening_hash=d['t0_snapshot_sha256'],run=cfg['run_id'],seed=cfg['seed'],student=aid,variant=variant,
                            origin='researcher_synthetic',response=ans,usage=usage,seconds=seconds,valid=valid)
                tmp=path.with_suffix('.tmp');tmp.write_text(encode(record))
                if valid:
                    tmp.replace(path);break
                tmp.replace(path.with_suffix(f'.failed-{os.environ.get("SLURM_JOB_ID","local")}-{attempt}.json'))
            else: raise ValueError('Snapshot response failed validation')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['calibrate','exposure'])
    parser.add_argument('source',type=Path);parser.add_argument('folder',type=Path)
    args=parser.parse_args();study(args.source,args.folder,args.mode)
