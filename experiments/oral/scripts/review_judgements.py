"""Collect traceable appraisal records for semantic review, without rewriting a run."""
import argparse
import json
from pathlib import Path


def judgements(data):
    events = {e['id']: e for e in data['events']}
    invalid = {e['parent'] for e in events.values() if e['kind'] in ('invalid_action', 'invalid_response')}
    snapshots = {(s['event'],s['actor']): s for s in data['snapshots']}
    courses = {c['id']: c['name'] for c in data['courses']}
    for call in data['calls']:
        eid = call['event']
        answer = call['response']
        if answer.get('action') != 'judge' or eid in invalid:
            continue
        actor = events[eid]['actor']
        state = snapshots[eid,actor]['state']
        source = state['seen'][answer['source']]
        reason = answer.get('assessment_reason') or answer['reason']
        course = courses[answer['course']]
        mentioned = [name for name in courses.values() if name.casefold() in reason.casefold()]
        flags = []
        if mentioned and course not in mentioned:
            flags.append('reason_names_a_different_course')
        if answer['dimension']=='workload' and 'weekly hours have not been announced' in source['text'].lower():
            flags.append('official_workload_unknown')
        yield dict(run_id=data['config']['run_id'],payload_sha256=data.get('payload_sha256'),
                   event=eid,minute=events[eid]['t'],actor=actor,course=course,dimension=answer['dimension'],
                   source=answer['source'],text=source['text'],read_minute=source['read'],
                   quote=answer['quote'],reason=reason,value=answer['value'],flags=flags,
                   audit_status='requires_semantic_check')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('bundle',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    rows=list(judgements(json.loads(args.bundle.read_text())))
    args.output.write_text(json.dumps(rows,ensure_ascii=False,indent=2))
