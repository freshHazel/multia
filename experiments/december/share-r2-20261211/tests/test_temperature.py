import json
import unittest
from unittest.mock import patch,Mock
from backend.peer_choice.model import Transport
from backend.peer_choice.sampling import wire_seed
from backend.peer_choice.ablation import matched_opening
from backend.peer_choice.engine import digest

class Sampling(unittest.TestCase):
    def test_wire(self):
        req=dict(messages=[dict(content='test'),dict(content='{}')],schema={},seed=42)
        for provider in ('vllm','ollama'):
            base=dict(provider=provider,endpoint='http://localhost:1',model='test')
            for k in (None,1,2,1):
                cfg=base if k is None else dict(base,temperature=.7,top_p=.8,sampling_seed=k)
                with patch('httpx.post') as post:
                    reply=Mock()
                    reply.json.return_value={'message':{'content':'{}'},'choices':[{'message':{'content':'{}'}}]}
                    post.return_value=reply
                    Transport(cfg)(req)
                    wire=post.call_args.kwargs['json']
                    params=wire.get('options',wire)
                    self.assertEqual(params['seed'],wire_seed(42,k))
                    self.assertEqual(params.get('top_p'),.8 if k else None)
                    self.assertEqual(params['temperature'],.7 if k else 0)
        self.assertEqual(len({wire_seed(42,k) for k in (None,1,2)}),3)
    def test_same_opening(self):
        cfg=dict(run_id='main',stage='network',seed=42,profile_version=4,academic_year=2,count=1,
                 recall_appraisals=True,scheduled_private_review=True,code_hash='first',pair_id='main')
        state=dict(private_opening=dict(event=2,course='C01'))
        frozen={'S01':state}
        base=dict(config=cfg,status='complete',snapshots=[dict(actor='S01',event=2,state=state)],
                  t0_snapshot_hash=digest(frozen),payload_sha256='checksum')
        for k in (1,2):
            repeat=dict(cfg,run_id='repeat',temperature=.7,top_p=.8,sampling_seed=k)
            self.assertEqual(matched_opening(base,repeat),frozen)
            self.assertEqual(repeat['opening_hash'],base['t0_snapshot_hash'])
            with self.assertRaises(ValueError):
                matched_opening(base,dict(cfg,seed=1,temperature=.7,sampling_seed=k))
