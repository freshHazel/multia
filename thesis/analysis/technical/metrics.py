import sqlite3,json,statistics as st,os
from collections import Counter
B='/tmp/claude-0/s/918753236982/scratchpad/r5/artifacts/fmp-peer-choice-3/'
RUNS={'Y2 natural':'v4e-y2-s42','Y3 natural':'v4e-y3-s42','Y2 independent':'v4e-y2-s42-independent','Y3 independent':'v4e-y3-s42-independent',
      'Y2 A1':'v4e-y2-s42-noreview','Y3 A1':'v4e-y3-s42-noreview','Y3 A2':'v4e-y3-s42-norecall'}
WALL={'v4e-y2-s42':'01:52:01','v4e-y3-s42':'02:09:11'}
out={}
def pct(v,p): v=sorted(v); return v[min(len(v)-1,int(round(p*(len(v)-1))))]
for name,run in RUNS.items():
    c=sqlite3.connect(B+run+'/study.sqlite')
    q=c.execute('select id,kind,actor,payload from queue').fetchall(); kinds=Counter(r[1] for r in q)
    calls=c.execute('select event,usage,seconds,response from calls').fetchall()
    toks=[];secs=[];fin=Counter();bykind=Counter();tok_kind={}
    kmap={r[0]:r[1] for r in q}
    for ev,u,s,resp in calls:
        u=json.loads(u) if u else {}
        t=u.get('total_tokens'); 
        if t: toks.append(t)
        if s: secs.append(s)
        fin[u.get('finish_reason')]+=1; k=kmap.get(ev,'?'); bykind[k]+=1; tok_kind.setdefault(k,[]).append(t or 0)
    snaps=c.execute('select count(*) from snapshots').fetchone()[0]
    # memory size: seen items at final snapshot per student
    mem=[]
    for (a,) in c.execute("select distinct actor from snapshots"):
        if not a.startswith('S'): continue
        stt=json.loads(c.execute('select state from snapshots where actor=? order by t desc,event desc limit 1',(a,)).fetchone()[0]); mem.append(len(stt.get('seen',{})))
    qual={}
    if os.path.exists(B+run+'/v4e-quality.json'): qual=json.load(open(B+run+'/v4e-quality.json'))
    ap={}
    if os.path.exists(B+run+'/appraisal-v2-analysis.json'): ap=json.load(open(B+run+'/appraisal-v2-analysis.json'))['counts']
    out[name]=dict(run=run,events=len(q),calls=len(calls),snapshots=snaps,validation_failed=kinds.get('validation_failed',0),
       tokens_total=sum(toks),tokens_mean=round(st.mean(toks)) if toks else None,tokens_p95=pct(toks,0.95) if toks else None,
       latency_mean=round(st.mean(secs),2) if secs else None,latency_p50=round(pct(secs,.5),2) if secs else None,latency_p95=round(pct(secs,0.95),2) if secs else None,
       finish=dict(fin),calls_by_kind=dict(bykind.most_common(8)),tok_by_kind={k:round(st.mean(v)) for k,v in tok_kind.items() if v and k in('appraise','opportunity','inbox_window','private_opening','reply_opportunity','deadline_final','private_reconsideration')},
       mem_mean=round(st.mean(mem),1),mem_max=max(mem),
       appraisal=dict(attempts=ap.get('attempts'),parse=ap.get('response_parse_rate'),claims=ap.get('total_claims'),passed=ap.get('passed_claims'),retries=ap.get('retries'),length=ap.get('length_rate')),
       quality={k:qual.get(k) for k in ('acceptance','claim_pass_rate','invalid_updates','completed_course_choices','student_messages','cited_at_submission')},
       wall=WALL.get(run))
    vf=[json.loads(r[3]) for r in q if r[1]=='validation_failed']; out[name]['vf_reasons']=dict(Counter((x.get('reason') or '')[:40] for x in vf)); out[name]['vf_tasks']=dict(Counter(x.get('task') for x in vf))
json.dump(out,open('/tmp/claude-0/s/918753236982/scratchpad/tech/metrics.json','w'),indent=1)
for k,v in out.items(): print(k,json.dumps({kk:vv for kk,vv in v.items() if kk not in('run',)}))
