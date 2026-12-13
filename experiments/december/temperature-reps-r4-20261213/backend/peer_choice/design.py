"""Freeze survey marginals before assigning synthetic persons, contacts and materials."""
import random
from . import VERSION
from ..interaction.natural import Q8, Q9, Q9_COUNTS, Q12

MARGINS = {
    'q9_band': dict(zip(('0','1–2','3–5','6–10','10+'), Q9_COUNTS, strict=True)),
    'sharing_style': dict(zip(('proactively shares','mainly with close friends','usually waits for questions',
                               'usually keeps information private'), (3,48,13,10), strict=True)),
    'history': dict(changed=36, maintained=31, unaffected=1, inexperienced=6),
    'reconsider_source': {'friend':13, 'older example':39, 'several peers':11, 'rarely':11},
}
TRUST = {name:dict(enumerate(counts, 1)) for name, counts in Q8.items()}

def apportion(weights, size):
    total = sum(weights.values())
    result = {k: v * size // total for k, v in weights.items()}
    order = sorted(weights, key=lambda k: -(weights[k] * size % total))
    for k in order[:size - sum(result.values())]:
        result[k] += 1
    return result

def assignments(weights, ids, seed, field, per_student=1):
    counts = apportion(weights, len(ids) * per_student)
    slots = [label for label, count in counts.items() for _ in range(count)]
    people = list(ids)
    random.Random(f'{VERSION}:{seed}:{field}').shuffle(people)
    return {p:[slots[i + j*len(ids)] for j in range(per_student)] for i,p in enumerate(people)}

def freeze_profiles(students, seed):
    ids = sorted(students)
    for field, weights in MARGINS.items():
        for actor, (value,) in assignments(weights, ids, seed, field).items():
            students[actor][field] = value
    for source, levels in TRUST.items():
        for actor, (level,) in assignments(levels, ids, seed, source).items():
            students[actor]['source_trust'][source] = level
    pairs = assignments(Q12, ids, seed, 'week_one_triggers', 2)
    bands = dict(zip(MARGINS['q9_band'], Q9, strict=True))
    for actor,s in students.items():
        rng = random.Random(f'network:{seed}:{actor}')
        degree = min(rng.randint(*bands[s['q9_band']]),len(ids)-1)
        people = rng.sample([p for p in ids if p!=actor],degree)
        s['contacts'] = {p:rng.choice((.3,.6,.9)) for p in people}
        s['relationship_type'] = {p:{.3:'weak_tie',.6:'classmate',.9:'close_friend'}[v] for p,v in s['contacts'].items()}
        s['known_intentions'] = {p:o for p,o in s['known_intentions'].items() if p in people}
        s.update(target_contacts=degree, week_one_triggers=pairs[actor])
        s.pop('threshold',None)

def end_minute(days):
    return days*1440 + 17*60
