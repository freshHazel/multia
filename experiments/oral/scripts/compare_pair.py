"""Compare one matched network and isolation run as a descriptive pair."""
import argparse
import json
from pathlib import Path

def initial(data):
    return {s['actor']:s['state'] for s in data['snapshots'] if s['t']==0}

def summarize(data):
    events=data['events']
    valid_calls={c['event']:c for c in data['calls']}
    for e in events:
        if e['kind'] in ('request_failed','invalid_response','invalid_action'):valid_calls.pop(e['parent'],None)
    prior={};rank_changed=set();belief_changed=set();first_cases={}
    received={};sent={}
    for e in events:
        if e['kind']=='sent':sent[e['id']]=e
        if e['kind']=='read':received[e['payload']['message'],e['actor']]=e
    def case(name,actor,event,**extra):
        first_cases.setdefault(name,dict(student=actor,event=event,**extra))
    for s in data['snapshots']:
        a=s['actor'];state=s['state'];prev=prior.get(a);prior[a]=s
        if prev is None:continue
        before=[x['course'] for x in prev['ranking']]
        after=[x['course'] for x in s['ranking']]
        if before!=after:rank_changed.add(a)
        if prev['state']['beliefs']!=state['beliefs']:
            belief_changed.add(a)
            if before[0]==after[0]:case('belief_change_with_same_top',a,s['event'],previous_event=prev['event'])
            elif valid_calls.get(s['event'],{}).get('response',{}).get('source') in state['seen']:
                case('sourced_change_of_top',a,s['event'],previous_event=prev['event'])
        if any(x['peer'] for x in s['ranking']):
            best_base=max((x for x in s['ranking'] if not x['excluded']),key=lambda x:x['base']+x['conditional'],default=None)
            if best_base and best_base['course']!=after[0]:case('peer_term_changes_top',a,s['event'])
    for mid,m in sent.items():
        times=set()
        for a in m['payload']['audience']:
            r=received.get((mid,a))
            if r:times.add(r['t'])
            else:case('unread_at_deadline',a,mid)
        if len(times)>1:case('different_read_times',m['actor'],mid,minutes=sorted(times))
    for e in events:
        if e['kind']=='document_read':case('document_verification',e['actor'],e['id'])
    case_types=['sourced_change_of_top','belief_change_with_same_top','document_verification','unread_at_deadline','different_read_times','peer_term_changes_top']
    calls=data['calls'];stats=data['analysis']
    return dict(run=data['config']['run_id'],status=data['status'],agents=len(prior),model_calls=len(calls),
        calls_per_student=len(calls)/len(prior),tokens_recorded=stats['total_tokens'],
        missing_usage=sum(c['usage'].get('unavailable',False) for c in calls),
        unique_senders=len({m['actor'] for m in sent.values()}),messages=len(sent),
        invited_messages=sum(bool(m['payload'].get('discussion_turn')) for m in sent.values()),
        deliveries=sum(e['kind']=='delivered' for e in events),read_receipts=len(received),
        unique_readers=len({a for (_,a) in received}),belief_changed_students=len(belief_changed),
        ranking_changed_students=len(rank_changed),top_changed_students=len(stats['changed_top']),
        decided=sum(s['state']['commitment']=='decided' for s in prior.values()),
        unresolved=sum(s['state']['commitment']=='deadline unresolved' for s in prior.values()),
        unique_budget_exhausted=len({e['actor'] for e in events if e['kind']=='budget_exhausted'}),
        final_outcomes={k:sum(s['state'].get('final_outcome')==k for s in prior.values()) for k in
                        ('submitted','defer','reserve','undecided','no_record_not_asked','asked_without_valid_record')} if data['config']['protocol'] in ('fmp-time-natural-2','fmp-time-natural-3','fmp-peer-choice-1','fmp-choice-process-1') else {},
        cases={k:first_cases.get(k) for k in case_types})

def compare_v2(network,isolation):
    from backend.peer_choice.engine import digest
    from backend.peer_choice.report import audit_run,inspect_run
    for run in (network,isolation):
        if run['config']['protocol']!='fmp-peer-choice-3' or run['status']!='complete':
            raise ValueError('incompatible version-two pair')
        if not audit_run(run)['validation']['passed']:
            raise ValueError('invalid trajectory')
        if run.get('payload_sha256')!=digest({k:v for k,v in run.items() if k!='payload_sha256'}):
            raise ValueError('bad checksum')
    left,right=network['config'],isolation['config']
    if left['stage']!='network' or right['stage']!='isolation':
        raise ValueError('expected natural and isolation pair')
    for key in ('model','revision','seed','count','days','budget','code_hash'):
        if left[key]!=right[key]:raise ValueError('unmatched '+key)
    for key in ('appraisal_protocol','appraisal_code_commit'):
        if left.get(key)!=right.get(key):raise ValueError('different '+key)
    if left.get('pair_id')!=right.get('pair_id') or left.get('require_deadline_choice',False)!=right.get('require_deadline_choice',False):
        raise ValueError('different paired condition or deadline rule')
    opening={s['actor']:s['state'] for s in network['snapshots'] if s['state'].get('private_opening',{}).get('event')==s['event']}
    frozen={s['actor']:s['state'] for s in isolation['snapshots'] if s['event']==1}
    if digest(opening)!=right['opening_hash'] or opening!=frozen:raise ValueError('different openings')
    def counts(run):
        info=inspect_run(run);ev=run['events']
        final={s['actor']:s['state'] for s in run['snapshots']}
        return dict(messages=sum(e['kind']=='sent' and bool(e['actor']) for e in ev),
            read_receipts=sum(r['read_at'] is not None and bool(r['from_student']) for r in info['messages']),
            unique_readers=len({r['to'] for r in info['messages'] if r['read_at'] is not None and r['from_student']}),
            belief_changed_students=len({s['actor'] for s in run['analysis']['belief_changes']}),
            decided=sum(bool(s.get('choice')) for s in final.values()),participants=len(info['participated']))
    if network['courses']!=isolation['courses'] or network['t0_snapshot_hash']!=isolation['t0_snapshot_hash'] or digest(frozen)!=network['t0_snapshot_hash']:
        raise ValueError('Mismatched frozen environment')
    return dict(protocol='fmp-peer-choice-3',t0_snapshot_hash=digest(frozen),unit='one matched pair of simulated networks',network_run=left['run_id'],
        isolation_run=right['run_id'],network=counts(network),isolation=counts(isolation))


def compare(network,isolation):
    if 'fmp-peer-choice-3' in (network['config']['protocol'],isolation['config']['protocol']):
        return compare_v2(network,isolation)
    left=network['config'];right=isolation['config']
    if left['stage'] not in ('network','pilot','exchange','pilot-exchange') or right['stage']!='isolation' or right.get('baseline')!=left['run_id']:
        raise ValueError('not a labeled matched pair')
    if left.get('discussion')!=right.get('discussion'):raise ValueError('different discussion designs')
    for key in ('protocol','code_hash','seed','budget','days','count','model','revision','documents'):
        if left[key]!=right[key]:raise ValueError('mismatch: '+key)
    if network['courses']!=isolation['courses'] or initial(network)!=initial(isolation):raise ValueError('different t0 environment')
    if any(d['status']!='complete' or not d['analysis']['validation']['passed'] for d in (network,isolation)):raise ValueError('incomplete or invalid')
    return dict(unit='one matched pair of simulated networks',network_run=left['run_id'],isolation_run=right['run_id'],network=summarize(network),isolation=summarize(isolation))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('network',type=Path);p.add_argument('isolation',type=Path);p.add_argument('output',type=Path)
    args=p.parse_args()
    result=compare(json.loads(args.network.read_text()),json.loads(args.isolation.read_text()))
    args.output.write_text(json.dumps(result,indent=2))
