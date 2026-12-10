"""Count source-linked student conversations using only committed observations."""
import json
from collections import defaultdict
from pathlib import Path

REGISTRY = json.loads(Path(__file__).with_name('experiment_registry.json').read_text())

def mechanism(run):
    events = {e['id']:e for e in run['events']}
    states = {(s['event'],s['actor']):s['state'] for s in run['snapshots']}
    receipts = {(e['kind'],e['payload']['message'],e['actor']):e for e in events.values()
                if e['kind'] in ('delivered','read')}
    chains = defaultdict(list)
    failed = {e['parent'] for e in events.values() if e['kind']=='validation_failed'}
    for call in run['calls']:
        event = events[call['event']]
        source = event['payload'].get('source','')
        if event['kind']!='appraise' or event['id'] in failed or not str(source).isdigit():
            continue
        msg = events[int(source)]
        actor = event['actor']
        p = msg['payload']
        if not msg['actor'] or not events[p['conversation']]['actor'] or not p['course_topic']:
            continue
        dl,rd = (receipts.get((kind,msg['id'],actor)) for kind in ('delivered','read'))
        assessment = states[event['id'],actor].get('last_peer_assessment',{})
        if not dl or not rd or not msg['t']<=dl['t']<=rd['t']<=event['t'] or assessment.get('source')!=source:
            continue
        if not assessment.get('claims') or 'before' not in assessment or 'after' not in assessment:
            continue
        chains[p['conversation']].append(dict(sender=msg['actor'],recipient=actor,message=msg['id'],delivery=dl['id'],
            read=rd['id'],appraisal=event['id'],courses=p['courses'],before=assessment['before'],after=assessment['after']))
    initiators = sorted({events[key]['actor'] for key in chains})
    courses = sorted({course for rows in chains.values() for row in rows for course in row['courses']})
    rule = REGISTRY['chain']
    passed = len(chains)>=rule['pilot_min_conversations']
    if run['config']['stage']=='network':
        passed = (len(chains)>=rule['formal_min_conversations'] and len(initiators)>=rule['formal_min_initiators']
                  and len(courses)>=rule['formal_min_named_courses'])
    return dict(passed=passed,conversations=len(chains),initiators=initiators,courses=courses,chains={str(k):v for k,v in chains.items()})
