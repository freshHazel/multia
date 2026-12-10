"""Summarise executed v2 measurements; keep retries and missing responses visible."""
from collections import Counter, defaultdict


def analysis(data):
    if data['config'].get('appraisal_protocol')!='v2':
        raise ValueError('Native v2 measurements required')
    events={e['id']:e for e in data['events']}
    states={(s['actor'],s['event']):s['state'] for s in data['snapshots']}
    rows=[]; attempts=[]
    for call in data['calls']:
        evt=events[call['event']]
        if evt['kind']!='appraise':continue
        r=call['usage']['appraisal_v2']
        actor=evt['actor']; source=evt['payload']['source']
        state=states[actor,evt['id']]
        entry=dict(event=evt['id'],student=actor,minute=evt['t'],source=source,
                   original_event=evt['parent'] if r['attempt']==2 else evt['id'],
                   finish_reason=call['usage'].get('finish_reason'),attempt=r['attempt'],adopted=r['adopted'],parsed=r['parsed'],error_codes=r['error_codes'])
        attempts.append(entry)
        applied=state.get('last_peer_assessment',{})
        accepted={c['index']:c for c in applied['claims']} if r['adopted'] else {}
        for claim in r['claims']:
            details=accepted.get(claim['index'],dict(status='failed',**claim))
            rows.append(dict(**entry,claim=details))
    rows.sort(key=lambda row:(row['minute'],row['event'],row['claim']['index']))
    status=Counter(row['claim']['status'] for row in rows)
    reasons=Counter(code for a in attempts for code in a['error_codes'])
    initial=sum(a['attempt']==1 for a in attempts)
    retries=len(attempts)-initial
    passed=sum(row['claim']['adopted'] for row in rows)
    parsed=sum(a['parsed'] for a in attempts)
    counts=dict(attempts=len(attempts),evaluations=initial,retries=retries,
                retry_rate=retries/initial if initial else None,
                responses_parsed=parsed,response_parse_rate=parsed/len(attempts) if attempts else None,
                attempts_without_observable_claims=len(attempts)-len({r['event'] for r in rows}),
                total_claims=len(rows),passed_claims=passed,claim_pass_rate=passed/len(rows) if rows else None,
                status={k:status[k] for k in ('evaluated_updated','evaluated_unchanged','failed')},
                error_attempts=dict(reasons))
    finishes=Counter(a['finish_reason'] or 'missing' for a in attempts)
    answered=[c['usage'] for c in data['calls'] if 'appraisal_v2' in c['usage'] and isinstance(c['usage'].get('raw_output'),str)]
    counts.update(finish_reasons=dict(finishes),length_rate=sum(u.get('finish_reason')=='length' for u in answered)/len(answered) if answered else None)
    observed={events[a['event']]['parent'] for a in attempts if a['attempt']==1}
    for parent in list(observed):
        while parent and events[parent]['kind'] in ('clarification_question','clarification_answer','clarification_received'):
            parent = events[parent]['parent']
        observed.add(parent)
    reads_without_appraisal=[e['id'] for e in events.values() if e['kind'] in ('read','document_read') and e['id'] not in observed]
    counts['reads_without_appraisal_attempt']=len(reads_without_appraisal)
    samples=defaultdict(list)
    trajectories={}
    for row in rows:
        c=row['claim']
        if not c['adopted']:continue
        for group in ([c['stance'],'uncertain_small_update'] if c['stance']=='uncertain' and c['tentative'] else [c['stance']]):
            if len(samples[group])<5:samples[group].append(row)
        if c['action']=='maintain':continue
        dim=c['dimension']
        sender=states[row['student'],row['event']]['seen'][row['source']].get('sender') if dim=='peer' else None
        key=(row['student'],None if sender else c['course'],dim,sender)
        baseline=c.get('previous_strength',c['before'])
        track=trajectories.setdefault(key,dict(student=key[0],course=key[1],dimension=dim,sender=sender,
                                   initial=baseline,including_tentative=baseline,excluding_tentative=baseline,
                                   including_course=c.get('previous_course',c['course']),excluding_course=c.get('previous_course',c['course'])))
        track['including_tentative']=c['after']
        track['including_course']=c['course']
        if not c['tentative']:
            track['excluding_tentative']=c['after']
            track['excluding_course']=c['course']
    return dict(protocol='v2',run_id=data['config']['run_id'],payload_sha256=data.get('payload_sha256'),
                counts=counts,reads_without_appraisal_attempt=reads_without_appraisal,attempts=attempts,claims=rows,sensitivity=list(trajectories.values()),
                review={key:samples[key] for key in ('accept','partly_accept','uncertain','reject','not_applicable','uncertain_small_update')})
