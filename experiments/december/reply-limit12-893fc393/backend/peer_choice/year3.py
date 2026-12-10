"""Opt-in academic-year scenario using aggregate survey data and synthetic estimates."""
import random

COHORT = 'year3'
SURVEY_GRADE_FIRST = 15
SURVEY_YEAR3 = 21

# Scenario assumptions on a 0–100 scale, with small student-specific variation.
GRADE_STARTS = {'C01': 68, 'C02': 77, 'C03': 62, 'C04': 71}


def apply(students, seed):
    candidates = sorted(actor for actor, state in students.items() if not state['topic_led'])
    target = round(len(students) * SURVEY_GRADE_FIRST / SURVEY_YEAR3)
    gpa_first = set(random.Random(f'year3:{seed}:gpa').sample(candidates, min(target,len(candidates))))
    for actor, state in students.items():
        profile = state['profile']
        profile['academic_stage'] = 3
        rng = random.Random(f'year3:{seed}:{actor}')
        if actor in gpa_first:
            state['goal'] = ('Protect my GPA for applications. I usually give a credible difference in expected '
                             'marks more weight than topic or assessment preferences.')
            priority = round(rng.uniform(.85,.99),2)
        else:
            priority = min(profile['grade_priority'],round(rng.uniform(.28,.50),2))
        profile['grade_priority'] = state['weights']['grade'] = priority
        estimates = {}
        for course, baseline in GRADE_STARTS.items():
            mark = baseline + rng.randint(-4,4)
            estimates[course] = mark
            state['beliefs'][course]['grade'] = dict(value=mark/100,unknown=False,
                source='synthetic personal opening estimate')
        state['personal_grade_estimates'] = estimates
        state['origins']['academic_stage'] = 'Configured Year 3 cohort'
        state['origins']['grade_priority'] = 'Synthetic profile inspired by 15 of 21 Year 3 responses in survey Q6'
        state['origins']['personal_grade_estimates'] = 'Synthetic opening expectations on a 0–100 scale; not official grades'


def decision_context(state):
    # Later belief updates supersede the opening estimate for that course.
    return {course:round(state['beliefs'][course]['grade']['value']*100)
            for course in state['personal_grade_estimates']}
