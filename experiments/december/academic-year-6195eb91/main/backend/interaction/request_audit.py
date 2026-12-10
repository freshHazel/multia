"""Audit the actual transport payload, including prompt and schema."""
import json


class ObserverLeak(ValueError):
    pass


PRIVATE_FIELDS = frozenset("""
    ranking weights peer_weight tentative_first python_first largest_score_term
    reported_rank_order explained_course observer_scores observer_rankings
    top_scored_course score_breakdown weighted_contributions best_recommended_course
    global_course_truth_not_accessed other_agents_private_position unread_message_body
    internal_control_group_label deadline_top isolation
""".split())


def restricted_fields(value):
    if isinstance(value, dict):
        found = PRIVATE_FIELDS.intersection(value)
        return found.union(*(restricted_fields(child) for child in value.values()))
    if isinstance(value, list):
        return set().union(*(restricted_fields(child) for child in value))
    return set()


def check_request(body):
    messages = body['messages']
    view = json.loads(messages[1]['content'])
    schema = body.get('guided_json', body.get('format'))
    fields = restricted_fields([view, schema])
    prompt = messages[0]['content'].lower()
    if any(term in prompt for term in ('ranking','score contribution','largest_score_term')):
        fields.add('system_prompt')
    return sorted(fields)
