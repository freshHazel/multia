"""Check exact visible evidence against sent text and frozen handbooks in replay order."""
import argparse
import json
from collections import defaultdict
from pathlib import Path

def audit(data):
    events=data['events']
    before={}
    for snap in data['snapshots']:
        before.setdefault(snap['event'],[]).append(snap)
    delivered=defaultdict(set)
    seen=defaultdict(dict)
    messages={}
    calls={c['event']:c for c in data['calls']}
    processed=set()
    errors=[]
    for e in events:
        actor=e['actor'];eid=e['id'];p=e['payload'];kind=e['kind']
        if e['parent'] is not None and e['parent'] not in processed:errors.append([eid,'invalid causal order'])
        if eid in processed:errors.append([eid,'duplicate event'])
        processed.add(eid)
        if kind=='sent':
            messages[eid]=e
            source=p.get('source')
            if source and not p.get('external') and actor:
                origin=seen[actor].get(str(source))
                if origin is None or origin[1]!=p['root']:errors.append([eid,'unread or incorrect root for relay'])
            reply=p.get('responds_to') or p.get('reply_to')
            if reply and str(reply) not in seen[actor]:errors.append([eid,'unread question'])
        if kind=='delivered':
            mid=p['message']
            if mid not in messages or actor not in messages[mid]['payload']['audience']:errors.append([eid,'delivery outside audience'])
            delivered[actor].add(mid)
        if kind=='read':
            mid=p['message']
            if mid not in delivered[actor]:errors.append([eid,'read before delivery'])
            m=messages[mid]['payload'];seen[actor][str(mid)]=(m['text'],m['root'])
        if kind=='document_read':
            c=p['course'];key='handbook-'+c;doc=data['config']['documents'][c]
            if e['t']<doc['available']:errors.append([eid,'document still unavailable'])
            seen[actor][key]=(doc['text'],key)
        if eid in calls and not set(calls[eid]['visible']).issubset(seen[actor]):
            errors.append([eid,'model context includes unread source'])
        for s in before.get(eid,[]):
            a=s['actor'];saved=s['state']['seen']
            if kind=='selection_open' and data['config']['protocol'] in ('fmp-time-natural-2','fmp-time-natural-3','fmp-peer-choice-1','fmp-choice-process-1'):
                for key,v in saved.items():
                    if key.startswith('prior-'+a+'-') and v.get('origin')=='synthetic' and v['read']<0:
                        seen[a][key]=(v['text'],v['root'])
            if {k:(v['text'],v['root']) for k,v in saved.items()}!=seen[a]:errors.append([eid,a,'private evidence differs from actual reading history'])
            for beliefs in s['state']['beliefs'].values():
                for b in beliefs.values():
                    if 'quote' in b and (b['source'] not in saved or b['quote'] not in saved[b['source']]['text']):
                        errors.append([eid,a,'belief without exact source quote'])
    return dict(passed=not errors,events=len(events),calls=len(calls),errors=errors)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('replay',type=Path)
    args=parser.parse_args()
    result=audit(json.loads(args.replay.read_text()))
    print(json.dumps(result))
    raise SystemExit(0 if result['passed'] else 1)
