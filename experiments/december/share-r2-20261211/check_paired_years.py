"""Check exact cross-year matching at the model boundary before requesting inference."""
from backend.peer_choice.engine import Study
from backend.peer_choice.model import prepare
from backend.peer_choice.message_submission import student_view
from backend.peer_choice.year3 import decision_context
import json
from backend.peer_choice.gates import REGISTRY


def inputs(year):
    cfg=dict(protocol='fmp-peer-choice-3',seed=42,count=30,days=5,budget=10,run_id='check',stage='network',
             academic_year=year,cohort=f'year{year}',profile_version=4,
             require_deadline_choice=True,appraisal_protocol='v2',
             personal_calendar=REGISTRY['personal_calendar'], **REGISTRY['deliberation'])
    study=Study(':memory:',cfg)
    try:
        study.initialize()
        result={}
        for actor in study.actors():
            state=study.state(actor)
            event=dict(actor=actor,t=540,kind='private_opening',payload={})
            request=prepare(study.cards,state,event,cfg)
            view=json.loads(request['messages'][1]['content'])
            assert view['own_estimated_marks_out_of_100']==state['personal_grade_estimates']
            assert view['profile']['academic_stage']==year
            assert view['profile']['grade_priority']==state['weights']['grade']
            assert not (state['gpa_first'] and state['topic_led'])
            state['private_opening']=dict(course=view['eligible'][0],alternative=view['eligible'][-1])
            advice=student_view(study.cards,state,actor,540,cfg)
            assert advice['own_estimated_marks_out_of_100']==decision_context(state)
            result[actor]=(state,view,advice)
        return result
    finally:
        study.db.close()


if __name__=='__main__':
    a,b=inputs(2),inputs(3)
    assert a.keys()==b.keys() and len(a)==30
    groups=[{k for k,(s,_,_) in cohort.items() if s['gpa_first']} for cohort in (a,b)]
    assert len(groups[0])==18 and len(groups[1])==21 and groups[0]<groups[1]
    for actor in a:
        for dataset in (a,b):
            state,view,advice=dataset[actor]
            del state['origins']['academic_stage'],state['origins']['grade_priority']
            for obj in (state,view,advice):
                del obj['profile']['academic_stage']
                if actor in groups[1]-groups[0]:
                    del obj['profile']['grade_priority']
            if actor in groups[1]-groups[0]:
                del state['weights']['grade'],state['goal'],state['gpa_first'],view['goal'],advice['personal_goal']
        assert a[actor]==b[actor],actor
    print('Matched 30 full opening states, model contexts and advice views; 18/21 GPA-first, 3 switches.')
