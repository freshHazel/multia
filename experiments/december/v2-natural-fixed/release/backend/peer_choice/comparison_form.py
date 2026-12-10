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


