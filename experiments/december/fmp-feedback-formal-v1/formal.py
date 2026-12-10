"""Run a natural network and fork once per qualifying reader of C02 advice."""
import argparse
import hashlib
import json
import os
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from feedback import BASE, NEXT, TEXTS, Study, Transport, readonly, run, write

WORDINGS = [TEXTS, {
    'neutral': 'On C02 my first assignment came back with written comments. I saved the comments alongside my copy of that assignment.',
    'timely': 'On C02 my first assignment came back with written comments. I had the comments before I began my next assignment.',
}]


def candidate(study, row):
    if row['kind'] != 'read':
        return
    actor = row['actor']
    mid = json.loads(row['payload'])['message']
    state = study.state(actor)
    if state.get('choice') or mid not in state['inbox']:
        return
    sender, raw = study.db.execute('select actor,payload from queue where id=?', (mid,)).fetchone()
    msg = json.loads(raw)
    opening = state['private_opening']
    if (sender and msg['channel']=='direct' and msg['audience']==[actor] and
            msg['course']=='C02' and not msg['is_question'] and
            'C02' in (opening['course'],opening['alternative'])):
        return dict(base=BASE,actor=actor,sender=sender,message=mid,event=row['id'],minute=row['t'],
                    goal=state['goal'],original=msg['text'],opening=opening,
                    leaning=state['personal_leaning'],budget_used=state.get('discretionary',0))


def baseline(study, model, root):
    cases = {}
    with ThreadPoolExecutor(2) as pool:
        while row := study.db.execute(NEXT).fetchone():
            if row['actor'] not in cases and (plan := candidate(study,row)):
                actor = plan['actor']
                folder = root/actor
                folder.mkdir(exist_ok=True)
                prefix = folder/'prefix.sqlite'
                with sqlite3.connect(prefix) as copy:
                    study.db.backup(copy)
                plan['checkpoint_sha256'] = hashlib.sha256(prefix.read_bytes()).hexdigest()
                plan['alternatives'] = WORDINGS[(len(cases)+study.cfg['seed'])%len(WORDINGS)]
                write(folder/'pilot.json',plan)
                cases[actor] = plan
            study.step_batch(model,pool)
    if not all(study.state(a).get('choice') for a in study.actors()):
        raise RuntimeError('Incomplete natural cohort')
    return cases


def main(seed, archive, root):
    with readonly(archive) as db:
        cfg = json.loads(db.execute('select config from run').fetchone()[0])
    assert cfg['appraisal_code_commit']==BASE and cfg['revision']==os.environ['FMP_MODEL_REVISION']
    assert cfg['budget']==10 and cfg['count']==30 and cfg['profile_version']==2
    cfg.update(seed=seed, run_id=f'feedback-formal-s{seed}',pair_id=f'feedback-formal-s{seed}',
               hardware_job_id=os.environ['SLURM_JOB_ID'],endpoint=os.environ['FMP_ENDPOINT'])
    root.mkdir(parents=True,exist_ok=False)
    archive = root/'natural.sqlite'
    study = Study(archive,cfg)
    study.initialize()
    cases = baseline(study,Transport(cfg),root)
    population = study.actors()
    study.db.close()
    write(root/'cohort.json',dict(seed=seed,students=population,eligible=list(cases)))
    pairs = []
    for index,actor in enumerate(cases):
        folder = root/actor
        arms = ('neutral','timely') if (index//2+seed)%2 else ('timely','neutral')
        run(folder,archive,folder/'pair',arms=arms)
        result=json.loads((folder/'pair/results.json').read_text())['arms']
        pairs.append(dict(actor=actor,**{arm:dict(immediate=r['reviews'][0]['response']['judgement'],
                    leaning=r['post_appraisal_leaning'],choice=r['submission']['course'],minute=r['minute'])
                    for arm,r in result.items()}))
        write(root/'pairs.json',pairs)
    n=len(pairs)
    net=sum(int(p['timely']['immediate']=='likely_in_time')-int(p['neutral']['immediate']=='likely_in_time')
            for p in pairs)
    write(root/'summary.json',dict(seed=seed,network_size=len(population),eligible=n,
         primary_paired_difference=net/n if n else None, different_submissions=sum(
             p['timely']['choice']!=p['neutral']['choice'] for p in pairs),pairs=pairs))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('seed',type=int,choices=[43,44])
    parser.add_argument('archive',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    main(args.seed,args.archive,args.output)
