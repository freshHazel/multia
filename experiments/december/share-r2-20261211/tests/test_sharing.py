import json
import unittest
from collections import Counter
from backend.peer_choice.engine import Study, awake, digest
from backend.peer_choice.gates import REGISTRY
from backend.peer_choice.model import validate
from review_run import sharing_checks

def setup(n,y):
    cfg=dict(protocol='fmp-peer-choice-3',seed=42,count=n,days=5,budget=10,stage='network',academic_year=y,
             cohort=f'year{y}',profile_version=4,share_opportunity=True,balanced_experience=True,peer_experience='relayed',
             personal_calendar=REGISTRY['personal_calendar'],**REGISTRY['deliberation'])
    study=Study(':memory:',cfg)
    study.initialize()
    return study

def schedule(s):
    return dict(s.db.execute("select actor,t from queue where kind='share_opportunity'"))

class Sharing(unittest.TestCase):
    def test_assignments_and_schedule(self):
        for n in (6,30):
            paired=[]
            for y in (2,3):
                s=setup(n,y)
                states={a:s.state(a) for a in s.actors()}
                pairs={a:(r['course'],r['topic']) for a,st in states.items() for r in st['seen'].values() if r['source_type']=='relayed'}
                self.assertEqual(Counter(c for c,t in pairs.values()),dict.fromkeys(('C01','C02') if n==6 else ('C01','C02','C03','C04'),1 if n==6 else 3))
                self.assertEqual(len(set(pairs.values())),len(pairs))
                sched=schedule(s)
                self.assertEqual(set(sched),set(pairs))
                for a,t in sched.items(): self.assertTrue(780<=t<=2520 and awake(states[a],t))
                for mode in ('network','isolation'):
                    cfg=dict(s.cfg,stage=mode,opening_hash=digest(states))
                    if mode=='network':cfg['ablation_of']='full'
                    branch=Study(':memory:',cfg);branch.initialize(states)
                    self.assertEqual(schedule(branch),sched if mode=='network' else {})
                    branch.db.close()
                paired.append((pairs,sched));s.db.close()
            self.assertEqual(*paired)
    def test_delivery(self):
        for action in ('share_group','share_contact','none'):
            s=setup(30,2)
            a=next(a for a in schedule(s) if s.state(a)['contacts'])
            state=s.state(a)
            eid,t=s.db.execute("select id,t from queue where actor=? and kind='share_opportunity'",(a,)).fetchone()
            e=dict(actor=a,t=t,id=eid,payload={},kind='share_opportunity')
            _,req=s.one(e)
            answer=dict(action=action,reason='personal decision')
            if action!='none':answer['text']='A senior told me C02 had design exercises. What do you think?'
            target=next(iter(state['contacts']))
            if action=='share_contact':answer['to']=target
            validate(req,answer)
            spent=state.get('discretionary',0);s.apply(e,state,answer)
            self.assertEqual(spent,state.get('discretionary',0))
            sent=s.db.execute("select id,payload from queue where parent=? and kind='sent'",(eid,)).fetchone()
            if action!='none':
                mid,p=sent
                self.assertTrue(json.loads(p)['share_opportunity'])
                deliveries=list(s.db.execute("select id,t,actor,payload from queue where parent=? and kind='delivered'",(mid,)))
                self.assertEqual({r[2] for r in deliveries},set(s.actors())-{a} if action=='share_group' else {target})
                for did,minute,rec,payload in deliveries:
                    dest=s.state(rec)
                    s.apply(dict(id=did,t=minute,actor=rec,kind='delivered',payload=json.loads(payload)),dest,None)
                    self.assertIn(str(mid),dest['previews'])
                    s.apply(dict(id=did,t=minute,actor=rec,kind='read',payload={'message':mid}),dest,None)
                    self.assertTrue(s.db.execute("select 1 from queue where parent=? and kind='reply_opportunity'",(did,)).fetchone())
            else:self.assertIsNone(sent)
            s.db.close()
    def test_threshold(self):
        good=dict(claim_pass_rate=.95,completed_course_choices=0,invalid_updates=0,holders=2,holders_shared=1,
                  share_opportunities=2,share_group=1,share_contact=0,share_none=1,experience_messages=1,one_per_holder=True)
        self.assertFalse(sharing_checks({'stage':'pilot'},good))
        for bad in [dict(holders_shared=0),dict(share_opportunities=1),dict(one_per_holder=False)]:
            self.assertTrue(sharing_checks({'stage':'pilot'},dict(good,**bad)))
