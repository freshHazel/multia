"""Incidental contact rates per available actor-day. All parameters are synthetic."""
import random

DAILY_PROBABILITY = {'low': .125, 'baseline': .25, 'high': .5}


def encounters(agents, seed, days, intensity):
    rng = random.Random(f'encounters:{seed}')
    for day in range(days):
        for actor, state in sorted(agents.items()):
            draw = rng.random()
            contacts = sorted(state['contacts'])
            if not contacts:
                continue
            partner = rng.choices(contacts, weights=[state['contacts'][x] for x in contacts])[0]
            first = state['contact_window']
            second = agents[partner]['contact_window']
            start, end = max(first[0], second[0]), min(first[1], second[1])
            if start < end:
                minute = day * 1440 + rng.randrange(start, end)
                if draw < DAILY_PROBABILITY[intensity]:
                    yield minute, actor, partner
