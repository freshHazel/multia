"""Personal circumstances in profile v3. Calendar draws are independent of the social arm."""
import random

CONFIDENCE = ('uncertain', 'tentative', 'confident')
BASIS = ('claimed_firsthand', 'relayed', 'opinion', 'unclear')


def initial_state(student, cards):
    return dict(available_hours=student['free_hours'], availability_reason=None,
                course_confidence={c['id']: 'unassessed' for c in cards},
                last_change=None)


def calendar(actor, seed, days, weekly_hours, policy):
    rng = random.Random(f'personal-calendar:{seed}:{actor}')
    if days < 1 or rng.random() >= policy['assignment_probability']:
        return []
    day = rng.randint(1, days)
    start, end = policy['notice_hour_window']
    minute = day * 1440 + rng.randrange(start * 60, end * 60)
    hours = min(weekly_hours, rng.randint(*policy['reserved_hours']))
    events = [(minute, -hours, 'An assignment in another course now needs time this week.')]
    if day < days and rng.random() < policy['next_day_release_probability']:
        events.append((minute + 1440, hours, 'The assignment was postponed until next week.'))
    return events


def record_hours(student, event):
    current = student['situation']
    before = current['available_hours']
    after = before + event['payload']['hours_delta']
    current['available_hours'] = after
    current['availability_reason'] = event['payload']['reason']
    current['last_change'] = dict(event=event['id'], kind='availability', before=before, after=after,
                                  reason=event['payload']['reason'])


def record_confidence(student, event, course, level, reason, source='', evidence=()):
    current = student['situation']
    before = current['course_confidence'].get(course)
    after = before if level == 'keep' else level
    if course:
        current['course_confidence'][course] = after
    # Paired controls import the opening, whose queue ID belongs to the natural run.
    reference = 'opening' if event['kind'] == 'private_opening' else event['id']
    current['last_change'] = dict(event=reference, kind='course confidence', course=course,
                                  before=before, after=after, reason=reason, source=source,
                                  evidence=list(evidence))


def sender_context(student, src):
    sender = src['sender']
    hint = student.get('contact_background', {}).get(sender)
    courses = [src.get('course'), *src.get('courses', [])]
    background = {k: hint[k] for k in ('course', 'year', 'basis')} if hint and hint['course'] in courses else None
    return dict(sender=sender, relationship=student['relationship_type'].get(sender, 'no recorded relationship'),
                channel=src['channel'], known_course_background=background)
