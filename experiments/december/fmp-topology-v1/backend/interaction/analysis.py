"""Recompute stored utility and audit evidence access without a model."""
from collections import Counter, defaultdict
import math
from .population import ranking
from .request_audit import check_request

def audit(data):
    events={e['id']:e for e in data['events']}
    reads={}; deliveries={}; errors=[['observer_leak','preflight']] if data['status']=='invalid_due_to_observer_leak' else []; changed=set(); prior={}; roots=defaultdict(lambda:defaultdict(set))
    for e in events.values():
        a=e['actor'];k=e['kind'];p=e['payload'];t=e['t']
        if e['parent'] and (e['parent'] not in events or events[e['parent']]['t']>t):errors.append(['trigger',e['id']])
        if k=='sent':
            roots[p['root']]['audience'].update(p['audience'])
        if k in ('read','delivered'):
            mid=p['message'];msg=events[mid];key=(mid,a)
            if a not in msg['payload']['audience'] or t<msg['t']:errors.append(['permission',e['id']])
            index=reads if k=='read' else deliveries
            if key in index or (k=='read' and (key not in deliveries or t<deliveries[key])):errors.append(['lifecycle',e['id']])
            index[key]=t
            roots[msg['payload']['root']][k].add(a)
    for snap in data['snapshots']:
        actor=snap['actor'];state=snap['state'];t=snap['t']
        if ranking(state,data['courses'],t)!=snap['ranking']:errors.append(['score',snap['event']])
        for key in state['seen']:
            if key.isdigit() and reads.get((int(key),actor),math.inf)>t:errors.append(['unread',key,actor])
        top=next((r['course'] for r in snap['ranking'] if not r['excluded']),None)
        if actor in prior and prior[actor]!=top:changed.add(actor)
        prior[actor]=top
    snapshots={(s['event'],s['actor']):s for s in data['snapshots']}
    latest={}
    changes=[]
    actions=Counter()
    for call in data['calls']:
        event=events[call['event']];a=event['actor'];answer=call['response']
        request=call['usage'].get('request')
        if request and data['config'].get('protocol')=='fmp-choice-process-1':
            violations=check_request(request)
            if violations:errors.append(['observer_leak',event['id'],violations])
        actions[answer.get('action','unknown')]+=1
        s=snapshots[(event['id'],a)]
        source=answer.get('source') or event['payload'].get('source')
        record=s['state']['seen'].get(str(source))
        if not record:continue
        root=record['root']
        if answer.get('action')=='judge':
            # Invalid responses retain their raw output, without credit for appraisal.
            if any(x['kind'] in ('invalid_response','invalid_action') and x['parent']==event['id'] for x in events.values()):continue
            roots[root]['judged'].add(a)
        if answer.get('action') in ('send','consult'):
            if any(x['parent']==event['id'] and x['kind'] in ('sent','document_read') for x in events.values()):
                roots[root]['acted'].add(a)
    for s in data['snapshots']:
        a=s['actor'];prev=latest.get(a);latest[a]=s
        if prev and prev['state']['beliefs']!=s['state']['beliefs']:
            changes.append(dict(actor=a,event=s['event'],time=s['t'],previous=prev['event'],
                same_top=prev['ranking'][0]['course']==s['ranking'][0]['course']))
    latency=sorted(c['seconds'] for c in data['calls'])
    called_events={c['event'] for c in data['calls']}
    failures=sum(e['kind'] in ('invalid_action','request_failed','invalid_response') for e in events.values())
    return dict(invalid_due_to_observer_leak=any(e[0]=='observer_leak' for e in errors),failures=failures,failure_rate=failures/len(latency) if latency else 0,
                retries=sum(bool(e['payload'].get('retry')) and e['id'] in called_events for e in events.values()),
                validation=dict(passed=not errors,errors=errors),counts=dict(Counter(e['kind'] for e in events.values())),
                diffusion={r:{k:sorted(v) for k,v in d.items()} for r,d in roots.items()},
                belief_changes=changes,proposed_actions=dict(actions),changed_top=sorted(changed),calls=len(latency),p50_seconds=latency[(len(latency)-1)//2] if latency else None,
                p95_seconds=latency[math.ceil(len(latency)*.95)-1] if latency else None,
                total_tokens=sum(c['usage'].get('total_tokens',0) for c in data['calls']))
