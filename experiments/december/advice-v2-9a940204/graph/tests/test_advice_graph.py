import json
from concurrent.futures import ThreadPoolExecutor

import pytest

from backend.peer_choice import VERSION
from backend.peer_choice.engine import Study
from backend.peer_choice.advice_graph import after_read


@pytest.mark.parametrize('mode,fail_answer', [('direct', False), ('clarify', False), ('clarify', True)])
def test_private_course_advice(mode, fail_answer):
    cfg = dict(protocol=VERSION, stage='pilot', count=5, seed=42, days=5, budget=10,
               profile_version=2, appraisal_protocol='v2', advice_mode=mode)
    study = Study(':memory:', cfg)
    study.initialize()
    with study.db:
        study.db.execute('update queue set done=1')
        study.message('S01', 700, 'S02', 'Software Design gives written feedback.', 1,
                      'encounter', study.state('S01'))
    tasks = []
    def respond(req):
        ctx = json.loads(req['messages'][1]['content'])
        task = ctx['task']
        tasks.append(task)
        if task == 'clarification_question':
            assert ctx['peer']=='S01' and ctx['student']=='S02'
            response = {'question':'When was feedback useful?'}
        elif task == 'clarification_answer':
            assert ctx['student']=='S01' and ctx['own_statement']=='Software Design gives written feedback.'
            assert ctx['question_from']=='S02'
            response = {} if fail_answer else {'answer':'I received feedback before the next exercise.'}
        elif task == 'appraise':
            evidence = list(ctx['read_sentences'])
            assert len(evidence)==(2 if mode=='clarify' and not fail_answer else 1)
            response = dict(claims=[dict(stance='accept', action='update', dimension='assessment',
                                         target_value=.75, confidence=.75, evidence_ids=evidence[-1:])],
                            leaning='', reason='Feedback timing matters.', questions=[])
        else:
            response = dict(action='none')
        return response, {}, 0.
    try:
        with ThreadPoolExecutor(1) as pool:
            while study.step_batch(respond, pool):
                pass
        state=study.state('S02')
        assert state['beliefs']['C02']['assessment']['value']==.75
        assert tasks.count('appraise')==1
        assert tasks.count('clarification_question')==int(mode=='clarify')
        assert tasks.count('clarification_answer')==(1+int(fail_answer))*int(mode=='clarify')
        if mode=='clarify' and not fail_answer:
            assert state['last_peer_assessment']['claims'][0]['quote']=='I received feedback before the next exercise.'
            assert study.state('S01')['clarification_dialogue'][0]['reader']=='S02'
    finally:
        study.db.close()


def test_submitted_reader_goes_direct():
    assert after_read('clarify', {}, True)=='appraise'
