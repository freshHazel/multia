"""Personal comparisons made before a final submission, with evidence from the reader's own inbox."""

FACTORS = ('course_understanding', 'current_priorities', 'studying_together')
STUDY_PLANS = ('not_applicable', 'suggested', 'reported_confirmed', 'unclear')


def comparison_factors(review):
    # Older run records use a list. The fixed fields each encode one factor.
    if 'factors' in review:
        return review['factors']
    return [factor for factor in FACTORS
            if (review['study_plan'] != 'not_applicable' if factor == 'studying_together'
                else review[factor] == 'relevant')]


def check_comparison(ctx, response, citations):
    review = response['comparison']
    first = response['leaning']
    if first and first == review['alternative']:
        return 'DUPLICATE_ALTERNATIVE'
    if review['effect'] == 'maintain' and (first != ctx['private_leaning'] or
            review['alternative'] != ctx['current_comparison']['alternative']):
        return 'MAINTAIN_CHANGED_OPTIONS'
    factors = comparison_factors(review)
    if len(set(factors)) != len(factors) or (review['effect'] == 'revise' and not factors):
        return 'COMPARISON_FACTORS'
    if ('studying_together' in factors) != (review['study_plan'] != 'not_applicable'):
        return 'STUDY_PLAN'
    if review['citation'] not in citations:
        return 'COMPARISON_CITATION'


def opening(state, answer):
    state['current_comparison'] = dict(leaning=answer['course'], alternative=answer['alternative'],
        tradeoff=answer['tradeoff'], reason=answer['reason'], active_peer_reasons={})


def reconsider(state, event, answer, source=''):
    current = state['current_comparison']
    before = {k:current[k] for k in ('leaning','alternative','tradeoff','reason')}
    first = answer['leaning']
    for factor in answer.get('retire_peer_reasons', []):
        current['active_peer_reasons'].pop(factor,None)
    review = answer.get('comparison')
    if review:
        from .appraisal_v2 import sentences
        material = state['seen'][source]
        quote = sentences(source, material['text'])[review['citation']]['text']
        record = dict(review, event=event, source=source, root=material['root'], sender=material['sender'],
                      quote=quote, reason=answer['reason'], factors=comparison_factors(review))
        if review['effect'] == 'revise':
            current.update(leaning=first, alternative=review['alternative'], tradeoff=answer['reason'],
                           reason=answer['reason'])
            for factor in record['factors']:
                current['active_peer_reasons'][factor] = dict(source=source, citation=review['citation'],
                    quote=quote, reason=answer['reason'], event=event, study_plan=review['study_plan'])
        state['last_preference_review'] = dict(record, before=before,
            after={k:current[k] for k in before})
    else:
        if first and first == current['alternative']:
            current['alternative'] = current['leaning']
        current.update(leaning=first, reason=answer['reason'])
        if first != before['leaning']:
            current['tradeoff'] = answer['reason']
