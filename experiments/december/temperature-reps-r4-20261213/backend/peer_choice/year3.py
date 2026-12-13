"""Opt-in academic-year cohorts using aggregate survey data and synthetic estimates.

Each cohort sets every student's academic year and gives a survey-based share of
practical (not topic-led) students an explicit GPA-protection goal. Survey Q6:
Year 2, 9 of 15 respondents and Year 3, 15 of 21 respondents agreed that, when
applications depend on GPA, they would favour a course with more secure marks.
Every student receives uncertain personal mark estimates for the four courses.
"""
import random

COHORTS = {
    'year2': dict(year=2, grade_first=9, respondents=15),
    'year3': dict(year=3, grade_first=15, respondents=21),
}
COHORT = 'year3'  # kept for older call sites

# Scenario assumptions on a 0–100 scale, with small student-specific variation.
GRADE_STARTS = {'C01': 68, 'C02': 77, 'C03': 62, 'C04': 71}


def apply(students, seed, cohort=COHORT):
    spec = COHORTS[cohort]
    year = spec['year']
    candidates = sorted(actor for actor, state in students.items() if not state['topic_led'])
    target = round(len(students) * spec['grade_first'] / spec['respondents'])
    # A single ordering makes the two proportions nested in the same network.
    random.Random(f'paired-year:{seed}:gpa').shuffle(candidates)
    if target > len(candidates):
        raise ValueError('GPA-first target exceeds available practical students')
    gpa_first = set(candidates[:target])
    for actor, state in students.items():
        profile = state['profile']
        profile['academic_stage'] = year
        rng = random.Random(f'paired-year:{seed}:{actor}:priority')
        if actor in gpa_first:
            state['goal'] = ('Protect my GPA for applications. I usually give a credible difference in expected '
                             'marks more weight than topic or assessment preferences.')
            priority = round(rng.uniform(.85, .99), 2)
        else:
            priority = min(profile['grade_priority'], round(rng.uniform(.28, .50), 2))
        profile['grade_priority'] = state['weights']['grade'] = priority
        mark_rng = random.Random(f'paired-year:{seed}:{actor}:marks')
        estimates = {}
        for course, baseline in GRADE_STARTS.items():
            mark = baseline + mark_rng.randint(-4, 4)
            estimates[course] = mark
            state['beliefs'][course]['grade'] = dict(value=mark/100, unknown=False,
                source='synthetic personal opening estimate')
        state['personal_grade_estimates'] = estimates
        state['gpa_first'] = actor in gpa_first
        state['origins']['academic_stage'] = f'Configured Year {year} cohort'
        state['origins']['grade_priority'] = (f"Synthetic profile inspired by {spec['grade_first']} of "
                                              f"{spec['respondents']} Year {year} responses in survey Q6")
        state['origins']['personal_grade_estimates'] = 'Synthetic opening expectations on a 0–100 scale; not official grades'


def decision_context(state):
    # Later belief updates supersede the opening estimate for that course.
    return {course: round(state['beliefs'][course]['grade']['value']*100)
            for course in state['personal_grade_estimates']}
