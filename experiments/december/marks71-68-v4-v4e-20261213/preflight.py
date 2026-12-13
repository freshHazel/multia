"""Check score changes and actual CLI initialization without consuming model responses."""
import copy
import json
import os
from pathlib import Path
from unittest.mock import patch
from backend.peer_choice import year3
from backend.peer_choice.__main__ import main
from backend.peer_choice.engine import Study, digest
from backend.peer_choice.gates import REGISTRY
from backend.peer_choice.model import prepare

assert year3.GRADE_STARTS == {'C01':68,'C02':71,'C03':68,'C04':71}
# Use the real CLI up to initialization. No model server is contacted.
os.environ.update(FMP_PROVIDER='vllm', FMP_MODEL='Qwen3-14B-AWQ',
                  FMP_MODEL_REVISION=REGISTRY['revision'], SLURM_JOB_ID='preflight',
                  FMP_CODE_COMMIT='preflight')
class Initialized(Exception):
    pass
original=Study.initialize
captured={}
def stop(study, frozen=None):
    original(study,frozen)
    captured.update(cards=copy.deepcopy(study.cards),config=copy.deepcopy(study.cfg),states={a:study.state(a) for a in study.actors()})
    study.db.close()
    raise Initialized
records=[]
for version in ('v4','v4e'):
    for year in (2,3):
        common=['--academic-year',str(year),'--cohort',f'year{year}','--require-deadline-choice',
                '--appraisal-v2','--profile-version','4','--deliberation-window','--reply-notifications']
        if version=='v4e':
            common+=['--evidence-gate','--peer-experience','relayed','--submission-evidence','--share-opportunity','--balanced-experience']
        rid=f'preflight-{version}-{year}'
        argv=['study','network',rid,*common,'--recall-appraisals']
        with patch('sys.argv',argv),patch.object(Study,'initialize',stop):
            try: main()
            except Initialized: pass
            else: raise AssertionError('CLI did not initialize')
        cfg=captured['config'];states=captured['states']
        assert len(states)==30 and sum(s['gpa_first'] for s in states.values())=={2:18,3:21}[year]
        for actor,s in states.items():
            for course,base in year3.GRADE_STARTS.items():
                value=s['personal_grade_estimates'][course]
                assert base-4<=value<=base+4 and round(100*s['beliefs'][course]['grade']['value'])==value
            ctx=json.loads(prepare(captured['cards'],s,dict(actor=actor,t=900,kind='opportunity',payload={}),cfg)['messages'][1]['content'])
            assert ctx['own_estimated_marks_out_of_100']==s['personal_grade_estimates']
        original_states=copy.deepcopy(states)
        with patch.object(year3,'GRADE_STARTS',{'C01':68,'C02':77,'C03':62,'C04':71}):
            year3.apply(original_states,42,f'year{year}')
        for actor,state in states.items():
            old=original_states[actor]['personal_grade_estimates']
            new=state['personal_grade_estimates']
            assert new['C01']==old['C01'] and new['C04']==old['C04']
            assert new['C02']==old['C02']-6 and new['C03']==old['C03']+6
        assert bool(cfg.get('evidence_gate'))==(version=='v4e')
        assert bool(cfg.get('share_opportunity'))==(version=='v4e')
        assert cfg['scheduled_private_review'] and cfg['recall_appraisals']
        records.append(dict(version=version,year=year,students=len(states),gpa_first=sum(s['gpa_first'] for s in states.values()),
                            score_ranges={c:[min(s['personal_grade_estimates'][c] for s in states.values()),max(s['personal_grade_estimates'][c] for s in states.values())] for c in year3.GRADE_STARTS},
                            initialization_hash=digest(states)))
print(json.dumps(records,indent=2))
