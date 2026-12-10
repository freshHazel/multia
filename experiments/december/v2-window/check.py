import json
import sys
from backend.peer_choice.__main__ import load
from backend.peer_choice.engine import Study
from backend.peer_choice.model import prepare
from backend.peer_choice.gates import REGISTRY


def before_run():
    for stage in ('network','isolation'):
        cfg=dict(protocol='fmp-peer-choice-3',count=30,seed=42,days=5,budget=10,
                 stage=stage,profile_version=2,academic_year=3,require_deadline_choice=True,
                 appraisal_protocol='v2',**REGISTRY['deliberation'])
        assert cfg['submission_open_minute']==3420
        study=Study(':memory:',dict(cfg,stage='network'))
        try:
            study.initialize()
            scheduled=study.db.execute("select count(distinct actor) from queue where kind='opportunity' and json_extract(payload,'$.source')='submission_open' and t>=3420").fetchone()[0]
            assert scheduled==30
            for actor in study.actors():
                state=study.state(actor)
                for t in (540,3419,3420):
                    event=dict(actor=actor,t=t,kind='opportunity',payload={})
                    req=prepare(study.cards,state,event,cfg)
                    menu=json.loads(req['messages'][1]['content'])['menu']
                    assert ('submit' in {m['action'] for m in menu})==(t>=3420)
        finally:
            study.db.close()
    print('30 students: correct menu before/at day 2 09:00, both arms')


def after_run(rid):
    network,control=load(rid),load(rid+'-independent')
    assert network['t0_snapshot_hash']==control['t0_snapshot_hash']
    assert not any(e['kind']=='sent' for e in control['events'])
    for study in (network,control):
        assert study['config']['submission_open_minute']==3420 and study['status']=='complete'
        events={e['id']:e for e in study['events']}
        submissions=[events[c['event']] for c in study['calls'] if c['response'].get('action')=='submit']
        assert len(submissions)==len({e['actor'] for e in submissions})==30
        assert min(e['t'] for e in submissions)>=3420
    print(rid,'matched and all 60 submissions respect the window')


if __name__=='__main__':
    if len(sys.argv)==1: before_run()
    else: after_run(sys.argv[1])
