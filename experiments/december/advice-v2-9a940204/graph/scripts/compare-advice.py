"""Compare two complete, within-opening matched network runs."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.peer_choice.__main__ import load
from backend.peer_choice.appraisal_analysis import analysis


def summarize(run):
    events = {e['id']: e for e in run['events']}
    submits = {}
    counts = Counter()
    updated = set()
    for call in run['calls']:
        e = events[call['event']]
        if call['response'].get('action') == 'submit':
            if e['actor'] in submits:
                raise ValueError('Duplicate submission')
            submits[e['actor']] = (e['t'], e['id'], call['response']['course'])
    for row in analysis(run)['claims']:
        if row['claim']['status']=='evaluated_updated':
            before = (row['minute'], row['event']) < submits[row['student']][:2]
            counts['changed_claims_before' if before else 'changed_claims_after'] += 1
            if before:
                updated.add(row['student'])
    receipts = Counter(e['payload']['outcome'] for e in events.values() if e['kind']=='clarification_received')
    questions = { (e['actor'], e['payload']['source']) for e in events.values()
                  if e['kind']=='clarification_question' }
    return dict(students=len(submits), submissions=submits, changed_claims_before=counts['changed_claims_before'],
                changed_claims_after=counts['changed_claims_after'], students_updated_before=len(updated),
                clarification_episodes=len(questions), clarification_outcomes=dict(receipts))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('direct')
    parser.add_argument('clarify')
    args = parser.parse_args()
    direct, clarify = load(args.direct), load(args.clarify)
    for run, mode in [(direct,'direct'), (clarify,'clarify')]:
        if run['config']['advice_mode']!=mode or run['status']!='complete' or not run['analysis']['validation']['passed']:
            parser.error('Expected a completed, validated '+mode+' run')
    for k in ('pair_id','seed','count','model','revision','budget','days','code_hash','opening_file_hash'):
        if direct['config'][k]!=clarify['config'][k]:
            parser.error('Unmatched '+k)
    if direct['t0_snapshot_hash']!=clarify['t0_snapshot_hash']:
        parser.error('Different opening states')
    a,b = summarize(direct),summarize(clarify)
    if a['submissions'].keys()!=b['submissions'].keys() or a['students']!=direct['config']['count']:
        parser.error('Unmatched students')
    pairs = [dict(student=actor, direct_course=c, clarify_course=b['submissions'][actor][2],
                  direct_minute=t, clarify_minute=b['submissions'][actor][0])
             for actor,(t,_,c) in sorted(a['submissions'].items())]
    print(json.dumps(dict(opening_hash=direct['t0_snapshot_hash'], direct=a, clarify=b, paired=pairs,
                          students_with_different_courses=sum(p['direct_course']!=p['clarify_course'] for p in pairs),
                          student_denominator=len(pairs)), indent=2))

if __name__=='__main__':
    main()
