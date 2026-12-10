"""Initial evidence stays with its holder. The inventory is observer-only."""
import random
import re

from ..interaction import natural, peer
from ..interaction.design import HANDBOOK
from ..interaction.population import population, practical_cohort

UNKNOWN = ['experienced workload', 'teaching style', 'grading habits', 'past difficulty']
COVERAGE = [['assessment', 'collaboration', 'presentation'], ['assessment', 'individual work', 'written feedback'],
            ['assessment', 'laboratory work', 'exam'], ['assessment', 'report', 'presentation']]


from .design import freeze_profiles
from .situation import initial_state


def cohort(n, seed, *, profile_version=4, academic_year=None):
    if profile_version not in (1, 2, 3, 4):
        raise ValueError('Unknown student profile version')
    cards, states = population(n, seed)
    for index, card in enumerate(cards,1):
        old = card['id']
        card['id'] = f'C{index:02}'
        card['version'] = 'synthetic-30-v1'
        for state in states.values():
            state['beliefs'][card['id']] = state['beliefs'].pop(old)
    if academic_year is not None:
        if academic_year not in (2, 3):
            raise ValueError('Expected academic year 2 or 3')
        for student in states.values():
            student['profile']['academic_stage'] = academic_year
    natural.initialize_profiles(states, cards, seed)
    practical_cohort(cards, states, seed, individual_profiles=profile_version>=2)
    freeze_profiles(states, seed)
    peer.prepare(states, cards, seed)
    for card, covered in zip(cards, COVERAGE, strict=True):
        card['handbook_directory'] = dict(covers=covered, unknown=UNKNOWN,
                                          unavailable=['weekly hours', 'expected grade', 'exact dates'])
    for aid, state in states.items():
        if profile_version >= 3:
            state['situation'] = initial_state(state, cards)
        rng = random.Random(f'sleep:{seed}:{aid}')
        state['course_order'] = rng.sample([c['id'] for c in cards],len(cards))
        state['profile_seeded_questions'] = list(state['open_questions'])
        state['handbook_available'] = False
        start = rng.randrange(9*60,12*60+1)
        state['contact_window'] = [start,start+rng.randrange(2*60,4*60+1)]
        state['sleep'] = dict(wake=rng.randrange(390, 511), bed=rng.randrange(1290, 1411), origin='synthetic')
    return cards, states


def stratum(s):
    if s['contact_background']:
        return 'known_course_background'
    return 'contacts_without_course_background' if s['contacts'] else 'no_contacts'


def dimension(text):
    for term, dim in [('workload|hours|time-consuming', 'workload'), ('feedback|instructor|teaching', 'teaching'),
                      ('grading|grades?', 'grade'), ('difficult', 'difficulty'), ('exam|assessment|presentation|assignment', 'assessment')]:
        if re.search(term, text, re.I):
            return dim
    return 'unspecified'


def inventory(cards, states, openings=None):
    units = []
    def add(cid, dim, text, source, year, holder, origin):
        units.append(dict(course=cid, dimension=dim, content=text, source_type=source,
                          year=year, holder=holder, origin=origin))
    for c, doc in zip(cards, HANDBOOK, strict=True):
        add(c['id'], 'public_card', c['description'], 'course_card', 'current', 'all', 'synthetic')
        for dim in ('slots','prerequisites','credits'):
            add(c['id'],dim,str(c[dim]),'eligibility_fact','current','all','synthetic')
        for field in doc.rstrip('.').split('. '):
            add(c['id'], dimension(field), field, 'handbook', 'current', 'handbook', 'synthetic')
    for aid,s in states.items():
        add(None,'personal_priority',s['goal'],'personal_tradeoff','opening',aid,'synthetic')
        add(None,'personal_experience',s['prior_experience'],'personal_experience','previous',aid,'synthetic')
        for contact,hint in s['contact_background'].items():
            add(hint['course'],'contact_background',f"{contact}: {hint['basis']}",'contact_hint',hint['year'],aid,hint['origin'])
        for e in s['seen'].values():
            add(e['course'],dimension(e['text']),e['text'],e['source_type'],e['year'],aid,e['origin'])
        for other,e in s['known_intentions'].items():
            add(e['course'],'peer_intent',f"{other}: {e['intent_status']}",'peer_intent','pre-opening',aid,e['origin'])
    matches=[]
    for aid,s in states.items():
        questions=list(s['open_questions'])
        if openings:questions+=openings[aid]['questions']
        for question in dict.fromkeys(questions):
            ids=[c['id'] for c in cards if c['name'].lower() in question.lower()]
            dim=dimension(question)
            matches.append(dict(student=aid,question=question,course=ids,dimension=dim,
                                candidate_holders=sorted({u['holder'] for u in units if u['holder'] in s['contacts']
                                and u['course'] in ids and u['dimension']==dim})))
    return dict(units=units,questions=matches,matching='Named course plus coarse dimension; candidate leads, not verified answers. Unspecified course/dimension stays unresolved.')
