"""Validate each archived condition and compare temperature repetitions with T=0."""
import csv
import json
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path
from statistics import mean
from backend.peer_choice.__main__ import load,location,write
from backend.peer_choice.sampling import wire_seed
from backend.peer_choice.evidence_gate import classify
from backend.peer_choice.appraisal_v2 import sentences

def chronology(run):
    ev={e['id']:e for e in run['events']}
    failed={e['parent'] for e in ev.values() if e['kind']=='validation_failed'}
    return ev,{ev[c['event']]['actor']:(ev[c['event']]['t'],c['event']) for c in run['calls']
               if c['event'] not in failed and c['response'].get('action')=='submit'}

def readers(rid):
    ev,sub=chronology(load(rid))
    return len({e['actor'] for e in ev.values() if e['kind']=='read' and ev[e['payload']['message']]['actor']
                and (e['t'],e['id'])<sub[e['actor']]})

def source(year):
    return f'v4e-y{year}-s42'

def check_base(year):
    rid=source(year)
    run=load(rid)
    c=run['config']
    assert run['status']=='complete' and run['analysis']['validation']['passed'] and run['mechanism']['passed']
    assert c['seed']==42 and c['count']==30 and c['profile_version']==4 and c['cohort']==f'year{year}' and c.get('temperature',0)==0
    q=json.loads((location(rid)/'v4e-quality.json').read_text())
    assert q['claim_pass_rate']>=.95 and q['invalid_updates']==q['completed_course_choices']==0
    return run

def table(folder):
    with (folder/'submissions.csv').open(encoding='utf-8-sig') as f:
        return {r['student']:r for r in csv.DictReader(f)}

def advice(year):
    base=location(source(year)+'-advice-limit12')
    zero=table(base)
    target=json.loads((base/'summary.json').read_text())['config']['selected']
    series=[]
    switches=Counter()
    concerns={}
    for k in range(6):
        folder=base if not k else location(base.name+f'-t0-7-s{k}')
        rows=table(folder)
        meta=json.loads((folder/'summary.json').read_text())['config']
        assert sorted(meta['selected'])==sorted(target) and len(target)==12 and set(rows)==set(zero) and len(rows)==30
        with sqlite3.connect((folder/'study.sqlite').resolve().as_uri()+'?mode=ro',uri=True) as db:
            if k:
                assert (meta['temperature'],meta['top_p'],meta['sampling_seed'])==(.7,.8,k)
                for raw,usage in db.execute('select request,usage from calls'):
                    wire=json.loads(usage)['request']
                    assert (wire['temperature'],wire['top_p'],wire['seed'])==(.7,.8,wire_seed(json.loads(raw)['seed'],k))
                failures,retries=db.execute('select sum(valid=0),sum(attempt=2) from sampling_attempts').fetchone()
            else:
                failures=retries=None
            for raw,answer in db.execute('select request,answer from calls'):
                ctx=json.loads(json.loads(raw)['messages'][1]['content'])
                if 'available_topics' in ctx and ctx['student'] in target:
                    plan=json.loads(answer)
                    if k and plan.get('personal_tradeoff'):
                        concerns.setdefault(ctx['student'],{})[k]=plan['personal_tradeoff']
        def changed(a,b):return [s for s in target if rows[s][a]!=rows[s][b]]
        a,b,c=changed('excerpts','no_reply'),changed('advice','no_reply'),changed('advice','excerpts')
        if k:switches.update(b)
        series.append(dict(seed=k or None,excerpts_vs_none=len(a),advice_vs_none=len(b),advice_vs_excerpts=len(c),
             no_reply_changed_vs_zero=sum(r['no_reply']!=zero[s]['no_reply'] for s,r in rows.items()),
             format_failures=failures,retries=retries))
    spread={}
    for col in ('excerpts_vs_none','advice_vs_none','advice_vs_excerpts','no_reply_changed_vs_zero'):
        vals=[r[col] for r in series[1:]]
        spread[col]=dict(min=min(vals),max=max(vals),mean=mean(vals))
    write(base.parent/f't1-year{year}-summary.json',dict(selected=target,runs=series,spread=spread,
          advice_exceeds_excerpts=sum(r['advice_vs_none']>r['excerpts_vs_none'] for r in series[1:]),
          switch_counts={s:switches[s] for s in target},stable={s:concerns.get(s,{}) for s,n in switches.items() if n>=3}))

def network_metrics(rid):
    run=load(rid); ev,sub=chronology(run)
    states={s['actor']:s['state'] for s in run['snapshots']}
    totals=Counter(); changed=set(); messages=[]
    for e in ev.values():
        if e['kind']=='sent' and e['actor']:messages.append(e['payload']['text'])
    for s in run['snapshots']:
        e=ev[s['event']];a=s['actor']
        appraisal=s['state'].get('last_peer_assessment',{})
        if appraisal.get('event')!=e['id'] or (e['t'],e['id'])>=sub[a]:continue
        for claim in appraisal.get('claims',[]):
            if claim.get('status')=='evaluated_updated':
                totals[s['state']['seen'][appraisal['source']]['source_type']+'/'+claim['stance']]+=1
                changed.add(a)
    text=[[row['text'] for row in sentences('m',msg).values()] for msg in messages]
    all_sentences=[s.strip().lower() for lines in text for s in lines]
    quality=json.loads((location(rid)/'v4e-quality.json').read_text())
    assert quality['claim_pass_rate']>=.95
    return dict(choices={a:s['choice'] for a,s in states.items()},from_opening=quality['changed_from_opening'],
                messages=len(messages),question_fraction=sum('?' in m for m in messages)/len(messages) if messages else None,
                experience_messages=sum(any(classify(s) in ('experience','relayed') for s in lines) for lines in text),
                distinct_sentence_fraction=len(set(all_sentences))/len(all_sentences) if all_sentences else None,
                pre_submission_updates=sum(totals.values()),students_updating=len(changed),source_stance=totals,
                submission_days=Counter(t//1440 for t,_ in sub.values()),claim_pass_rate=quality['claim_pass_rate'],
                opening=run['t0_snapshot_hash'])

def compare(year):
    rid=source(year)
    expected=load(rid)['t0_snapshot_hash']
    rows=[]
    for k in range(4):
        name=rid+(f'-t0-7-s{k}' if k else '')
        n,i=network_metrics(name),network_metrics(name+'-independent')
        assert n['opening']==i['opening']==expected
        rows.append(dict(seed=k or None,paired_differences=sum(c!=i['choices'][a] for a,c in n['choices'].items()),natural=n,independent=i))
    write(location(rid).parent/f't2-year{year}-summary.json',rows)

if __name__=='__main__':
    action=sys.argv[1]
    if action=='choose':print(3 if readers(source(3))>readers(source(2)) else 2)
    elif action=='check':check_base(int(sys.argv[2]))
    elif action=='advice':advice(int(sys.argv[2]))
    elif action=='compare':compare(int(sys.argv[2]))
