"""Acceptance of native appraisals under the amended formal release criteria."""
from .appraisal_analysis import analysis
from .gates import REGISTRY


RELEASE_CRITERIA = {
    'min_claim_pass_percent': 80,
    'min_parse_percent': 98,
    'max_length_percent_exclusive': 1,
    'minimum_answers': None,
}


def thresholds(answers, attempts, parsed, claims, valid, lengths, missing_finish):
    return {
        'response_parse_rate': attempts > 0 and 100 * parsed >= RELEASE_CRITERIA['min_parse_percent'] * attempts,
        'claim_pass_rate': claims > 0 and 100 * valid >= RELEASE_CRITERIA['min_claim_pass_percent'] * claims,
        'length_rate': answers > 0 and missing_finish == 0 and 100 * lengths < RELEASE_CRITERIA['max_length_percent_exclusive'] * answers,
    }


def assess(data, measures=None):
    cfg = data['config']
    expected = dict(stage='pilot', count=5, days=5, appraisal_protocol='v2',
                    require_deadline_choice=True, provider='vllm', model=REGISTRY['model'],
                    revision=REGISTRY['revision'], appraisal_max_tokens=4096, appraisal_max_claims=3,
                    small_update_step=.05, smoke_observation_days=[2, 3, 4, 5], smoke_response_target=100)
    if (any(cfg.get(k) != v for k, v in expected.items()) or cfg['seed'] not in (7, 11)
            or not cfg.get('hardware_job_id') or not cfg.get('appraisal_code_commit')):
        raise ValueError('Wrong run for native smoke acceptance')
    counts = (measures or analysis(data))['counts']
    calls = [c['usage'] for c in data['calls'] if 'appraisal_v2' in c['usage']]
    for usage in calls:
        body = usage['request']
        if (body['max_tokens'] != cfg['appraisal_max_tokens']
                or body['guided_json']['properties']['claims']['maxItems'] != cfg['appraisal_max_claims']):
            raise ValueError('Recorded appraisal request differs from the smoke protocol')
    answers = [u for u in calls if isinstance(u.get('raw_output'), str)]
    missing = sum(not u.get('finish_reason') for u in answers)
    lengths = sum(u.get('finish_reason') == 'length' for u in answers)
    checks = thresholds(len(answers), len(calls), counts['responses_parsed'], counts['total_claims'],
                        counts['passed_claims'], lengths, missing)
    return dict(answers=len(answers), checks=checks, counts=counts, lengths=lengths,
                length_rate=lengths/len(answers) if answers else None, missing_finish_reason=missing,
                passed=all(checks.values()) and data['analysis']['validation']['passed']
                       and data['status'] in ('complete', 'smoke_sampled'))
