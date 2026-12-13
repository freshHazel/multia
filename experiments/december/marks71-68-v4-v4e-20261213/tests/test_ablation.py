import json
import unittest
from backend.peer_choice.ablation import matched_opening
from backend.peer_choice.engine import Study,digest
from backend.peer_choice.gates import REGISTRY
from backend.peer_choice.model import prepare

class Ablation(unittest.TestCase):
    def test_conditions(self):
        for version in (3,4):
            cfg=dict(protocol='fmp-peer-choice-3',count=6,days=5,budget=10,stage='pilot',seed=42,profile_version=version,academic_year=2,
                     personal_calendar=REGISTRY['personal_calendar'],scheduled_private_review=True,recall_appraisals=True,
                     code_hash='original',pair_id='full',run_id='full',**REGISTRY['deliberation'])
            base=Study(':memory:',cfg)
            base.initialize()
            frozen={a:base.state(a) for a in base.actors()}
            rows=[]
            for i,(a,s) in enumerate(frozen.items(),2):
                s['private_opening']=dict(event=i,course='C01')
                rows.append(dict(event=i,actor=a,state=s))
            ref=dict(config=cfg,snapshots=rows,t0_snapshot_hash=digest(frozen),payload_sha256='archive',status='complete')
            for key in ('scheduled_private_review','recall_appraisals'):
                variant=dict(cfg,run_id='ablation',code_hash='revised')
                variant[key]=False
                with self.assertRaises(ValueError):
                    matched_opening(ref,dict(variant,academic_year=3))
                start=matched_opening(ref,variant)
                replay=Study(':memory:',variant)
                replay.initialize(start)
                self.assertEqual(digest({a:replay.state(a) for a in replay.actors()}),ref['t0_snapshot_hash'])
                a=next(iter(start));state=replay.state(a)
                event=dict(id=999,actor=a,t=900,kind='opportunity',payload={})
                replay.apply(event,state,dict(action='wait',wait_hours=1,reason='review'))
                self.assertEqual(bool(replay.db.execute("select 1 from queue where kind='private_reconsideration'").fetchone()),variant['scheduled_private_review'])
                state['private_review']={'reason':'test'}
                state['seen']['h']=dict(text='A lab',source_type='official',course='C01')
                for course in replay.cards:
                    state['beliefs'][course['id']]['grade'].update(source='h',updated=880)
                ctx=json.loads(prepare(replay.cards,state,event,variant)['messages'][1]['content'])
                self.assertEqual('own_recent_review' in ctx,variant['scheduled_private_review'])
                self.assertEqual('my_assessed_course_attributes' in ctx,variant['recall_appraisals'])
                replay.db.close()
            base.db.close()
