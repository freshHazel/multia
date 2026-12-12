import json,sqlite3,csv
from math import comb
from collections import Counter,defaultdict
B='/tmp/claude-0/s/918753236982/scratchpad/r5/artifacts/fmp-peer-choice-3/'
def mc(b,c):
    n=b+c; k=min(b,c); return min(1,2*sum(comb(n,i) for i in range(k+1))/2**n) if n else 1
def load(run,openref=None):
    d=json.load(open(B+run+'/decision-trajectories.json')); c=sqlite3.connect(B+run+'/study.sqlite'); out={}
    for s,L in d.items():
        op=next((e for e in L if e['stage']=='private_opening'),None)
        sub=next((e for e in L if (e.get('executed_action') or {}).get('action')=='submit'),None)
        st=json.loads(c.execute('select state from snapshots where actor=? order by t,event limit 1',(s,)).fetchone()[0])
        out[s]=dict(open=op['response']['course'] if op else (openref[s]['open'] if openref else None),sub=sub['executed_action']['course'] if sub else None,
          subm=sub['minute'] if sub else None,subev=sub['event'] if sub else None,stage=sub['stage'] if sub else None,reason=(sub['executed_action'].get('reason') if sub else None),
          ev=(sub['executed_action'].get('evidence_used') if sub else None),gpa=st['gpa_first'],est=st['personal_grade_estimates'])
    return out,c
def proc(R,c):
    rows=c.execute('select id,t,kind,actor,payload from queue').fetchall(); byid={r[0]:r for r in rows}
    sk={s:(v['subm'],v['subev']) for s,v in R.items() if v['subm'] is not None}
    cnt=defaultdict(lambda:[0,set()])
    for i,t,k,a,p in rows:
        if a not in sk or not (t,i)<sk[a]: continue
        if k=='read':
            pl=json.loads(p); m=byid.get(int(pl['message'])) if str(pl.get('message','')).isdigit() else None
            k='peer_read' if (m and m[3] in sk) else 'other_read'
        if k in('sent','peer_read','document_read','appraise','private_reconsideration','wait_scheduled'):
            cnt[k][0]+=1; cnt[k][1].add(a)
    return {k:(v[0],len(v[1])) for k,v in cnt.items()}
RES={}
for y in (2,3):
    nat,cn=load(f'v4e-y{y}-s42'); r={}
    print(f'===== Year {y}')
    for cond in ('independent','noreview','norecall'):
        run=f'v4e-y{y}-s42-{cond}'
        try: R,c=load(run,nat)
        except Exception as e: print(cond,'ERR',e); continue
        miss=[s for s,v in R.items() if v['sub'] is None]
        dn={s for s in nat if nat[s]['sub']!=nat[s]['open']}; dc={s for s in R if R[s]['sub'] is not None and R[s]['sub']!=nat[s]['open']}
        pdiff=[(s,nat[s]['sub'],R[s]['sub']) for s in nat if R[s]['sub'] is not None and R[s]['sub']!=nat[s]['sub']]
        print(cond,'missing',miss,'final',sorted(Counter(str(v['sub']) for v in R.values()).items()),'dev',[(s,nat[s]['open'],R[s]['sub']) for s in dc],
              'pdiff',pdiff,'mcnemar p=%.3f'%mc(len(dn-dc),len(dc-dn)),'days',sorted(Counter(v['subm']//1440 for v in R.values() if v['subm']).items()),
              'proc',proc(R,c))
        try:
            q=json.load(open(B+run+'/v4e-quality.json')); print('  quality',{k:q.get(k) for k in('student_messages','experience_messages','private_reviews','cited_at_submission','updates_before_submission','wait_actions','changed_from_opening','acceptance')})
            rq=json.load(open(B+run+'/remaining-questions.json')); print('  remaining',Counter(v['status'] for v in rq.values()))
        except Exception as e: print('  noq',e)
        r[cond]=(R,pdiff)
    # advice
    S=list(csv.DictReader(open(B+f'v4e-y{y}-s42-advice-limit12/submissions.csv',encoding='utf-8-sig')))
    sm=json.load(open(B+f'v4e-y{y}-s42-advice-limit12/summary.json'))
    sel=sm['config']['selected']; print('selected',sel, 'cols',list(S[0].keys()))
    rec=[x for x in S if x['student'] in sel]
    for x in rec: print('  ',x['student'],x['opening'],x['no_reply'],x['excerpts'],x['advice'],x.get('topics'),'gpa',nat[x['student']]['gpa'])
    dev={a:{x['student'] for x in rec if x[a]!=x['opening']} for a in('no_reply','excerpts','advice')}
    for a,b in (('excerpts','no_reply'),('advice','no_reply'),('advice','excerpts')):
        print(' ',a,'vs',b,'dev',len(dev[a]),len(dev[b]),'disc',len(dev[a]-dev[b]),len(dev[b]-dev[a]),'p=%.3f'%mc(len(dev[a]-dev[b]),len(dev[b]-dev[a])))
    print(' summary counts',{k:{kk:vv for kk,vv in v.items()} for k,v in sm['counts'].items()})
    rqa=json.load(open(B+f'v4e-y{y}-s42-advice-limit12/remaining-questions.json'))
    print(' remaining adv',Counter((x['arm'],x['status']) for x in rqa if x['student'] in sel) if isinstance(rqa,list) else type(rqa))
    print(' natural sub of recipients',[(s,nat[s]['sub']) for s in sel])
