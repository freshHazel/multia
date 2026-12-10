"""Export native pair measurements and review samples into the v2 namespace only."""
import argparse
import random
from collections import Counter, defaultdict
import csv
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.peer_choice.__main__ import load
from backend.peer_choice.appraisal_analysis import analysis
from scripts.export_study import export


def write_failure_tables(root, run, measure):
    events = {event['id']: event for event in run['events']}
    invalid = Counter(row['event'] for row in measure['claims'] if not row['claim']['adopted'])
    by = {key: defaultdict(Counter) for key in ('source_type', 'student', 'day')}
    for attempt in measure['attempts']:
        source = attempt['source']
        if source.startswith('handbook-'):
            source_type = 'official'
        else:
            source_type = 'peer statement' if events[int(source)]['actor'] else 'environment'
        keys = dict(source_type=source_type, student=attempt['student'], day=attempt['minute'] // 1440)
        for key, value in keys.items():
            counts = by[key][value]
            counts['attempts'] += 1
            counts.update(attempt['error_codes'])
            counts['invalid_claims'] += invalid[attempt['event']]
    for key, groups in by.items():
        codes = sorted({code for counts in groups.values() for code in counts}
                       - {'attempts', 'invalid_claims'}, reverse=True)
        fields = ['attempts', *codes, 'invalid_claims']
        with (root / f'failures-by-{key}.csv').open('w', newline='') as out:
            writer = csv.writer(out)
            writer.writerow([key, *fields])
            for value, counts in sorted(groups.items()):
                writer.writerow([value, *(counts[field] for field in fields)])


def main(root):
    runs=[load(f'{name}30-required-appraisal-v2-five-day-s42') for name in ('natural','control')]
    if any(d['config'].get('appraisal_protocol')!='v2' or not d['config'].get('appraisal_code_commit') or
           not d['config'].get('require_deadline_choice') or d['config']['seed']!=42 for d in runs):
        raise ValueError('Expected two native v2 deadline runs')
    root.mkdir(parents=True,exist_ok=True)
    pair,_=export(*runs,root)
    if any(pair[k]['decided']!=30 for k in ('network','isolation')):raise ValueError('Incomplete submissions')
    measures=[analysis(d) for d in runs]
    write_failure_tables(root, runs[0], measures[0])
    reviews={}
    for key in measures[0]['review']:
        pooled=[dict(run_id=m['run_id'],**row) for m in measures for row in m['claims'] if row['claim']['adopted']]
        if key=='uncertain_small_update':
            pool=[row for row in pooled if row['claim']['stance']=='uncertain' and row['claim']['tentative']]
            limit=10
        else:
            pool=[row for row in pooled if row['claim']['stance']==key]
            limit=5
        chosen=random.Random('formal-s42/'+key).sample(pool,min(limit,len(pool)))
        reviews[key]=dict(available=len(pool),available_in_sample=len(chosen),shortfall=limit-len(chosen),claims=chosen)
    (root/'review-sample.json').write_text(json.dumps(reviews,ensure_ascii=False,indent=2)+'\n')
    with (root/'quality.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['run_id','evaluations','attempts','retries','retry_rate','responses_parsed','response_parse_rate','length_rate','total_claims','passed_claims','claim_pass_rate','evaluated_updated','evaluated_unchanged','failed'])
        w.writeheader()
        for m in measures:
            c=m['counts'];w.writerow({k:v for k,v in dict(run_id=m['run_id'],**c,**c['status']).items() if k in w.fieldnames})
    with (root/'sensitivity.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['run_id','student','course','dimension','sender','initial','including_tentative','excluding_tentative','including_course','excluding_course'])
        w.writeheader()
        for m in measures:
            for row in m['sensitivity']:w.writerow(dict(run_id=m['run_id'],**row))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=Path('research/appraisal-v2/formal'))
    main(parser.parse_args().out)
