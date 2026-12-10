import pytest
from backend.interaction.peer import validate_decision, grounded_schema

CTX = dict(task='private_reconsideration',eligible=['2','4'],courses=[
    dict(id='2',name='Software Design',description='Design software in staged exercises.'),
    dict(id='4',name='Interaction Research',description='Investigate user needs through case analysis.')],
    state=dict(seen={'handbook-2':dict(course='2',text='Software has individual design exercises.')}))

def test_wrong_course_evidence_cannot_change_leaning():
    reply=dict(action='reflect',course='4',decision_evidence='handbook-2 | Software has individual design exercises.',
               reason='Software Design has individual design exercises.')
    with pytest.raises(ValueError,match='source must belong'):
        validate_decision(CTX,reply)

def test_wrong_course_reason_cannot_accompany_valid_quote():
    reason='Interaction Research helps me investigate. Software Design uses case analysis.'
    reply=dict(action='reflect',course='4',decision_evidence='card-4 | Investigate user needs through case analysis.',
               decision_reason=reason,reason=reason)
    with pytest.raises(ValueError,match='Name the selected course'):validate_decision(CTX,reply)
    reason='Interaction Research lets me study user needs through case analysis.'
    validate_decision(CTX,dict(reply,reason=reason,decision_evidence='card-4 | Investigate user needs through case analysis.'))
    with pytest.raises(ValueError):validate_decision(CTX,dict(reply,reason='Software Design is my choice.',decision_reason=reason))

def test_deadline_only_allows_valid_submission():
    ctx=dict(CTX,task='commit')
    branches=[dict(properties=dict(action=dict(enum=[a]),course=dict(enum=['2','4'])),required=['action']) for a in ['commit','defer','reserve','undecided']]
    assert [b['properties']['action']['enum'] for b in grounded_schema(ctx,dict(oneOf=branches))['oneOf']]==[['commit'],['commit']]
    with pytest.raises(ValueError):validate_decision(ctx,dict(action='defer'))
    with pytest.raises(ValueError):validate_decision(ctx,dict(action='commit',course=''))


def test_appraisal_separates_read_course_from_personal_preference():
    ctx = dict(CTX, task='appraise', course_grounded_appraisal=True)
    answer = dict(action='judge', course='2', personal_leaning='4',
                  decision_evidence='card-4 | Investigate user needs through case analysis.',
                  decision_reason='Case analysis helps me study user needs.')
    validate_decision(ctx, answer)
    for reason in ('I prefer Software Design.', 'The handbook-2 structure suits me.',
                   'Software has individual design exercises.'):
        with pytest.raises(ValueError):
            validate_decision(ctx, dict(answer, decision_reason=reason))
