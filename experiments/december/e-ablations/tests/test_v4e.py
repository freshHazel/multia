import json
import unittest
from backend.peer_choice import appraisal_v2 as app, evidence_gate as gate
from backend.peer_choice.materials import cohort
from backend.peer_choice.network_experiences import allocate, ACCOUNTS
from backend.peer_choice.message_experiences import ACCOUNTS as senior
from backend.peer_choice.year3 import apply
from backend.peer_choice.model import prepare, validate
from backend.decision import constraints

class V4E(unittest.TestCase):
    def test_classes(self):
        for text,kind in [('Has anyone taken this course recently and can share their experience?','question'),
            ("I'm considering Software Design (C02) for its alignment with my career goals.",'intention'),
            ("I haven't taken C03 yet, but I'm interested in it.",'no_experience'),
            ('I took C02 last year and found the structured feedback helpful.','experience'),
            ('A Year 4 student told me the C03 labs were short.','relayed'),
            ('The current handbook lists a case report and a short oral presentation.','fact'),
            ('Let me know if you need more help!','other')]:
            self.assertEqual(gate.classify(text),kind)
    def test_claim(self):
        src=dict(course='C02',text="Anyone tried it? I'm considering C02. I took C03 last year.",source_type='peer statement',root='msg')
        ctx=dict(evidence_gate=True,source=src,source_id='m',eligible=['C02','C03'])
        schema,_=app.contract(ctx,['career'])
        for branch in schema['properties']['claims']['items']['oneOf']:
            props=branch['properties']
            if 'dimension' in props:
                self.assertEqual(props['evidence_ids']['items']['enum'],['m:3'])
        claim=dict(action='update',stance='accept',dimension='career',course='C03',confidence=.5,target_value=.75)
        for i,code in enumerate(['NON_INFORMATIVE_EVIDENCE','INTENT_AS_ATTRIBUTE',None],1):
            claim['evidence_ids']=[f'm:{i}']
            self.assertEqual(app.error_code(claim,ctx),code)
        self.assertEqual(app.error_code(dict(claim,action='small_update',stance='uncertain'),ctx),'STANCE_ACTION')
        row=dict(claim,adopted=True,quotes=['I took C03 last year.'],evidence_types=['experience'])
        state=dict(seen={'m':src},beliefs={'C03':{'career':{'value':.5}}})
        app.apply(state,'m',{},dict(claims=[row],header_valid=False),1,2)
        self.assertEqual(state['beliefs']['C03']['career']['value'],.75)
        ctx['source']=dict(src,text='Anyone tried it?')
        schema,_=app.contract(ctx,['career'])
        self.assertTrue(all('dimension' not in b['properties'] for b in schema['properties']['claims']['items']['oneOf']))
    def test_holders(self):
        for y,mode,n,own,relay in [(2,'relayed',6,0,2),(2,'relayed',30,0,12),(3,'relayed',30,0,12),(3,'mixed',30,6,8)]:
            cards,states=cohort(n,42)
            apply(states,42,f'year{y}')
            allocate(states,cards,dict(seed=42,academic_year=y,peer_experience=mode))
            rows=[(s,e) for s in states.values() for e in s['seen'].values()]
            for typ,count in [('firsthand',own),('relayed',relay)]:
                self.assertEqual(sum(e['source_type']==typ for _,e in rows),count)
            for s,e in rows:
                if e['source_type']=='firsthand':
                    eligible=[c['id'] for c in cards if not constraints(s['profile'],c)]
                    self.assertNotIn(e['course'],eligible)
                    self.assertGreaterEqual(len(eligible),3)
        sentences=lambda texts:{x['text'] for t in texts for x in app.sentences('s',t).values()}
        self.assertFalse(sentences(t for rows in ACCOUNTS.values() for t in rows)&sentences(t for rows in senior.values() for t in rows.values()))
    def test_submission(self):
        cards,states=cohort(30,42)
        state=states['S01']
        for key,t in [('old',899),('late',901)]:
            state['seen'][key]=dict(read=t,source_type='official')
        req=prepare(cards,state,dict(actor='S01',t=900,kind='deadline_final',payload={}),
                    dict(stage='network',seed=42,days=5,submission_evidence=True,require_deadline_choice=True))
        ctx=json.loads(req['messages'][1]['content'])
        row=dict(action='submit',course=ctx['eligible'][0],reason='schedule',evidence_used=['old'])
        validate(req,row)
        for ids in [['late'],['unread'],['old','old']]:
            with self.assertRaises(ValueError):
                validate(req,dict(row,evidence_used=ids))
