"""Exercise the fixed form with a peer statement and with a clarification answer."""
import copy
import json
from backend.peer_choice.materials import cohort
from backend.peer_choice.model import prepare
from backend.peer_choice.appraisal_v2 import evaluate
from backend.peer_choice.gates import REGISTRY

cards,states=cohort(30,42,profile_version=2,academic_year=2)
for mode in ('direct','clarify'):
    for actor,state in states.items():
        cfg=dict(seed=42,stage='network',days=5,profile_version=2,advice_mode=mode,
                 appraisal_protocol='v2',require_deadline_choice=True,**REGISTRY['deliberation'])
        assert not cfg.get('recall_appraisals') and not cfg.get('reply_notifications')
        state=copy.deepcopy(state)
        event=dict(actor=actor,t=600,kind='opportunity',payload={})
        ctx=json.loads(prepare(cards,state,event,cfg)['messages'][1]['content'])
        assert not ctx['submission_available']
        first=ctx['eligible'][0];alt=next(iter(ctx['eligible'][1:]),'')
        state.update(private_opening=dict(alternative=alt),personal_leaning=first)
        source=dict(source_type='peer statement',text='The labs were weekly.',sender='S01',course=first)
        state['seen']['10']=source
        event.update(kind='appraise',payload=dict(source='10'))
        if mode=='clarify':
            state['seen']['11']=dict(source,text='I completed six labs.')
            event['payload'].update(clarification='11',question='How many?')
        req=prepare(cards,state,event,cfg)
        form=req['schema']['properties']['comparison']['properties']
        assert set(form)=={'effect','course_understanding','current_priorities','study_plan','alternative','citation'}
        citation='11:1' if mode=='clarify' else '10:1'
        response=dict(claims=[dict(stance='uncertain',action='maintain',evidence_ids=[citation],confidence=.5)],
                      leaning=first,questions=[],reason='The schedule fits.',
                      comparison=dict(effect='maintain',alternative=alt,citation=citation,
                                      course_understanding='relevant',current_priorities='not_relevant',study_plan='not_applicable'))
        assert evaluate(req,response,1)['adopted']
        response['comparison']['factors']=['course_understanding','course_understanding']
        assert not evaluate(req,response,1)['adopted']
        del response['comparison']['factors']
        response['comparison']['citation']='wrong'
        assert not evaluate(req,response,1)['adopted']
print('Passed fixed-field and invalid-evidence checks in both modes for 30 students.')
