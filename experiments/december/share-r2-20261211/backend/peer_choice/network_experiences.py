"""Synthetic student-held accounts. Independent of the senior-advice materials."""
import random
import re

from ..decision import constraints

NAMES = dict(C01='Data Practice', C02='Software Design', C03='Intelligent Systems', C04='Interaction Research')
TOPICS = {'workload': 'hours|workload|time|busy', 'assessment': 'assessment|marks?|grades?|exam|rubric',
          'feedback': 'feedback|comments?|teaching', 'team': 'team|group|partner|collaborat',
          'practice': 'practic|skill|project|lab|career'}
ACCOUNTS = {
    'C01': [
        'Cleaning two inconsistent tables took a whole afternoon. A template saved time on the next dataset.',
        'The rubric gave separate credit for checking missing values. A tidy chart alone earned little credit.',
        'The tutor annotated three rows of my spreadsheet. That example made the revision straightforward.',
        'Our pair split the cleaning tasks. Reconciling different column names added an evening of work.',
        'I reused the validation notebook on a second dataset. It caught a unit error before the presentation.'],
    'C02': [
        'Drawing two interface diagrams took one evening. A changed requirement meant redrawing both.',
        'The design rubric rewarded explaining one rejected option. The sample answer showed how much detail to give.',
        'Comments on the first design sketch arrived before the next exercise. I could correct the dependency direction.',
        'Reviewing a partner’s interface uncovered a missing error case. Coordinating our second review took three days.',
        'Refactoring one module in the workshop clarified the pattern. Applying it to a larger example was harder.'],
    'C03': [
        'One lab finished within the scheduled session. Rerunning the third experiment took a second evening.',
        'A practice exam asked us to interpret two conflicting metrics. Memorising the formulas was insufficient.',
        'The demonstrator traced one incorrect prediction with me. That explanation helped on the next lab.',
        'Discussing two model outputs with a classmate exposed a data split error. The final write-up was individual.',
        'Changing one feature in the lab altered the error pattern. Repeating the exercise helped me explain overfitting.'],
    'C04': [
        'Recruiting two interviewees took longer than coding the interviews. One cancellation delayed the report.',
        'The report rubric gave credit for linking observations to a design change. Decorative screens earned little.',
        'A tutor challenged my first interview prompt in a rehearsal. Rewording it produced clearer answers.',
        'A partner took notes during a ten-minute usability session. We disagreed on two observations and reviewed them.',
        'I tested a paper prototype on two tasks. The second test exposed a navigation problem the first missed.'],
}

def allocate(states, cards, cfg):
    balanced=cfg.get('balanced_experience') and cfg['peer_experience']=='relayed'
    label='network-experience-balanced' if balanced else 'network-experience'
    rng = random.Random(f"{label}:{cfg['seed']}")
    actors = sorted(states)
    rng.shuffle(actors)
    n = len(actors)
    mixed = cfg['peer_experience']=='mixed' and cfg['academic_year']==3
    firsthand = round(n*6/30) if mixed else 0
    if firsthand:
        eligible = {a:{c['id'] for c in cards if not constraints(states[a]['profile'],c)} for a in actors}
        possible = sorted((a for a in actors if len(eligible[a])>=3), key=lambda a:-len(eligible[a]))
        if len(possible)<firsthand:
            raise ValueError('Not enough students can retain three choices')
        holders=possible[:firsthand]
        actors=holders+[a for a in actors if a not in holders]
    total = firsthand + round(n*(8 if mixed else 12)/30)
    deck = [(course, topic, text) for course, entries in ACCOUNTS.items()
            for topic, text in zip(TOPICS, entries, strict=True)]
    rng.shuffle(deck)
    for index, actor in enumerate(actors):
        state = states[actor]
        state['seen'] = {k:v for k,v in state['seen'].items() if v['source_type'] not in ('firsthand','relayed')}
        state['contact_background'] = {}
        if index >= total:
            continue
        own = index < firsthand
        options=[item for item in deck if not own or len(eligible[actor]-{item[0]})>=3]
        if balanced:
            course_id=list(ACCOUNTS)[index % len(ACCOUNTS)]
            options=[item for item in options if item[0]==course_id]
        course, topic, detail = options[0]
        deck.remove(options[0])
        prefix = f'I took {course} last year.' if own else f'A Year 4 student told me about {course}:'
        entry = dict(text=f'{prefix} {detail}', source_type='firsthand' if own else 'relayed',
                     course=course, topic=topic, origin='synthetic', year='previous academic year',
                     read=-1, sender=actor if own else 'Year 4 student', root=f'experience-{actor}')
        state['seen'][entry['root']] = entry
        if own:
            state['profile']['completed_courses'].append(course)
            state['profile']['exclude_completed_electives'] = True
            if sum(not constraints(state['profile'], c) for c in cards)<3:
                raise ValueError('Fewer than three courses available')
    for state in states.values():
        for other in state['contacts']:
            for row in states[other]['seen'].values():
                if row['source_type']=='firsthand':
                    state['contact_background'][other]=dict(course=row['course'],year=row['year'],origin='synthetic',
                                                            basis='Previously mentioned taking this course')

def relevant(state, question):
    courses = {cid for cid,name in NAMES.items() if cid.lower() in question.lower() or name.lower() in question.lower()}
    topics = {topic for topic, pattern in TOPICS.items() if re.search(pattern, question, re.I)}
    return [row for row in state['seen'].values() if row.get('topic') in TOPICS
            and (not courses or row['course'] in courses) and (not topics or row['topic'] in topics)]
