"""Construct the process-protocol model input without using the observer projection."""
import random

from ..decision import constraints


def select(record, keys):
    return {key: record[key] for key in keys.split() if key in record}


def build(actor, state, courses, minute, trigger, source, social):
    order = list(courses)
    random.Random(f"cards:{state['scenario_seed']}:{actor}").shuffle(order)
    cards = [select(c, 'id name description slots prerequisites assessment_structure') for c in order]
    visible = select(state, 'name goal free_hours sharing_style prior_experience question commitment choice personal_leaning')
    visible['profile'] = select(state['profile'], 'academic_stage major interests career_goals unavailable_slots max_credits risk_tolerance')
    visible['contacts'] = dict(state['contacts'])
    visible['contact_background'] = {k: select(v, 'course year basis') for k, v in state['contact_background'].items()}
    visible['known_intentions'] = {k: select(v, 'course source sent intent_status expired') for k, v in state['known_intentions'].items()}
    visible['open_questions'] = list(state['open_questions'])
    keys = list(state['seen'])
    if trigger != 'private_opening':
        keys = sorted(keys, key=lambda k: state['seen'][k]['read'])[-6:]
    if source and source not in keys:
        keys.append(source)
    visible['seen'] = {k: select(state['seen'][k], 'text course year source_type sender channel sent read speech intent') for k in keys}
    visible['inbox'] = list(state['inbox'][:16])
    visible['questions'] = {k: select(v, 'read status') for k,v in state.get('questions', {}).items()
                            if k in keys and 'read' in v and v['status']=='pending'}
    if 'private_opening' in state:
        visible['private_opening'] = select(state['private_opening'], 'course reason questions')
    if trigger!='private_opening':
        visible['judgements'] = {
            cid: {dim: select(b,'quote source updated applicable_year confidence') for dim,b in beliefs.items() if 'updated' in b}
            for cid,beliefs in state['beliefs'].items()
        }
        if state.get('last_peer_assessment'):
            visible['last_appraisal'] = select(state['last_peer_assessment'], 'message assessment quote reason judgment_change before after')
        visible['sent'] = [select(m, 'time text channel audience') for m in state.get('outbox',[])[-3:]]
    return dict(student=actor, time=minute, trigger=trigger, source=source, state=visible, courses=cards,
                eligible=[c['id'] for c in order if not constraints(state['profile'], c)],
                group_available=social and state['target_contacts'] > 0,
                read_handbooks=[k for k in state['seen'] if k.startswith('handbook-')],
                handbooks_available=True)
