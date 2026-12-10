"""Summarize genuine communication opportunities, actual exposure and private outcomes."""
import argparse
from collections import Counter
import json
from pathlib import Path

def report(data):
    if data['config']['protocol'] not in ('fmp-peer-choice-1','fmp-choice-process-1'):raise ValueError('peer protocol required')
    if data['config']['stage']=='exposure':raise ValueError('assigned exposure is excluded from natural communication rates')
    events={e['id']:e for e in data['events']}
    messages={i:e for i,e in events.items() if e['kind']=='sent'}
    reads=[e for e in events.values() if e['kind']=='read']
    calls={c['event']:c['response'] for c in data['calls']}
    positions={};choices={};assessments={};opportunities=[];can_send=set();with_preference=set()
    prior_states={}
    for s in data['snapshots']:
        a=s['actor'];state=s['state'];i=s['event']
        if 'private_opening' in state:positions[a]=state['private_opening']
        choices[a]=dict(choice=state.get('choice'),outcome=state.get('final_outcome'),leaning=state.get('personal_leaning'),python_first=s['ranking'][0]['course'])
        order=state.get('option_orders',{}).get(str(i),[])
        if 'send' in order:
            can_send.add(a)
            if prior_states.get(a,{}).get('personal_leaning'):with_preference.add(a)
            tr=state.get('last_expression_opportunity',{})
            opportunities.append(dict(student=a,event=i,trace=tr if tr.get('event')==i else None,
                                      failure=tr.get('event')!=i))
        prior_states[a]=state
        assess=state.get('last_peer_assessment',{})
        if assess.get('event')==i:assessments[a,str(assess['message'])]=assess
    senders={e['actor'] for e in messages.values()};groups={k:set() for k in ('choice','reason','question')}
    for e in messages.values():
        answer=calls.get(e['parent'],{})
        for k in ('choice','reason'):
            if answer.get('shares') in (k,'both'):groups[k].add(e['actor'])
        if e['payload'].get('speech')=='question':groups['question'].add(e['actor'])
    outcomes=Counter(); statuses=Counter(); followups=set();first=set();evaluated=set();chains=[]
    for read in reads:
        a=read['actor'];mid=read['payload']['message'];msg=messages[mid];assessment=assessments.get((a,str(mid)))
        status=assessment['assessment'] if assessment else 'unprocessed'
        statuses[status]+=1
        if status!='unprocessed':evaluated.add(a)
        followup=[e['id'] for e in messages.values() if e['actor']==a and
                  (str(e['payload'].get('reply_to'))==str(mid) or
                   assessment and e['parent']==assessment['event'] and e['payload'].get('speech')=='question')]
        if followup:followups.add((a,mid))
        if a not in first:
            first.add(a)
            if assessment is None or status=='unprocessed':result='insufficient evidence'
            elif not assessment['after']:result='reserved'
            elif assessment['before']!=assessment['after']:result='changed leaning'
            else:result=assessment.get('judgment_change','unmeasured')+' judgment; same leaning'
            outcomes[result]+=1
        chains.append(dict(sender=msg['actor'],opening=positions.get(msg['actor']),sent=mid,text=msg['payload']['text'],
                           recipient=a,read=read['id'],assessment=assessment,followup_messages=followup,root=msg['payload']['root'],
                           intervening_reads=[e['id'] for e in data['events'] if assessment and e['actor']==a and
                               e['kind'] in ('read','document_read') and (read['t'],read['id'])<(e['t'],e['id'])<
                               (events[assessment['event']]['t'],assessment['event'])]))
    valid_opportunities={o['student'] for o in opportunities if not o['failure']}
    def fraction(numerator,denominator):
        return dict(numerator=numerator,denominator=denominator,rate=numerator/denominator if denominator else None)
    delivered_pairs={(e['payload']['message'],e['actor']) for e in events.values() if e['kind']=='delivered'}
    read_pairs={(e['payload']['message'],e['actor']) for e in reads}
    encounter_ids={e['id'] for e in events.values() if e['kind']=='encounter'}
    used={e['parent'] for e in messages.values() if e['parent'] in encounter_ids}
    return dict(unit='one simulated network',condition=data['config']['stage'],
                run=data['config']['run_id'],run_kind=data['config'].get('run_kind'),protocol=data['config']['protocol'],
                metrics=dict(sent_with_valid_opportunity=fraction(len(senders & valid_opportunities),len(valid_opportunities)),
                             read_per_delivery=fraction(len(read_pairs),len(delivered_pairs)),
                             course_utterance_per_encounter=fraction(len(used),len(encounter_ids))),
                encounter_events=sorted(encounter_ids),used_encounters=sorted(used),
                failed_only_opportunities=sorted(can_send-valid_opportunities),students=len(choices),with_send_opportunity=len(can_send),with_private_preference_at_opportunity=len(with_preference),
                expression_counts={k:len(v & can_send) for k,v in groups.items()},silent=sorted(valid_opportunities-senders),
                no_send_opportunity=sorted(choices.keys()-can_send),sent=len(messages),
                deliveries=sum(e['kind']=='delivered' for e in events.values()),reads=len(reads),unique_readers=len(first),
                readers_with_evaluation=len(evaluated),evaluation_rate=len(evaluated)/len(first) if first else None,
                read_pair_status=dict(statuses),read_pairs_with_followup=len(followups),first_read_outcomes=dict(outcomes),private_positions=positions,final=choices,
                opportunities=opportunities,chains=chains)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('bundle',type=Path);args=p.parse_args()
    print(json.dumps(report(json.loads(args.bundle.read_text())),indent=2,ensure_ascii=False))
