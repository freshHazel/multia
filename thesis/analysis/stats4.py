import json,sqlite3,re
from collections import Counter,defaultdict
B='/tmp/claude-0/s/918753236982/scratchpad/r4/artifacts/fmp-peer-choice-3/'
OUT={}
for y in (2,3):
    R=B+f'v4e-y{y}-s42/'
    S=json.load(open(f'/tmp/claude-0/s/918753236982/scratchpad/work/v4e_y{y}.json'))
    c=sqlite3.connect(R+'study.sqlite')
    rows=c.execute('select id,t,kind,actor,payload from queue').fetchall(); byid={r[0]:r for r in rows}
    subkey={s:(v['subm'],v['subev']) for s,v in S.items()}
    o={}
    a=json.load(open(R+'appraisal-v2-analysis.json'))
    cl=[x['claim'] for x in a['claims']]
    pre=[x for x in cl if (x['minute'],x['event'])<subkey.get(x.get('student') or '',(10**9,0))]
    for x,raw in zip(cl,a['claims']): x['student']=raw['student']
    pre=[x for x in cl if (x['minute'],x['event'])<subkey[x['student']]]
    o['stance_all']=Counter(x['stance'] for x in cl); o['status_all']=Counter(x['status'] for x in cl)
    o['stance_pre']=Counter(x['stance'] for x in pre); o['upd_pre']=sum(x['status']=='evaluated_updated' for x in pre)
    o['upd_pre_students']=len({x['student'] for x in pre if x['status']=='evaluated_updated'})
    o['evtypes']=Counter(t for x in cl for t in (x.get('evidence_types') or []))
    o['tentative_upd']=sum(1 for x in cl if x['status']=='evaluated_updated' and x.get('tentative'))
    # source of appraisal: handbook vs message
    def srctype(src):
        src=str(src)
        if src.startswith('handbook'): return 'handbook'
        if src.isdigit():
            m=byid.get(int(src))
            if not m: return 'other'
            p=json.loads(m[4])
            if m[3] in S: return 'experience' if p.get('experience') or p.get('share') or 'experience' in json.dumps(p)[:4000].lower() and m[2]=='sent' and p.get('kind')=='share' else 'peer'
            return 'system'
        return 'other'
    o['appraise_src']=Counter(srctype(raw['source']) for raw in a['claims'])
    # submission evidence
    ev=Counter(); nev=Counter(); evkind_by=defaultdict(set)
    traj=json.load(open(R+'decision-trajectories.json'))
    for s,L in traj.items():
        sub=next(e for e in L if (e.get('executed_action') or {}).get('action')=='submit')
        used=sub['executed_action'].get('evidence_used') or []
        nev[len(used)]+=1
        for u in used:
            k='handbook' if str(u).startswith('handbook') else ('peer message' if str(u).isdigit() else ('private/prior' if 'prior' in str(u) else 'other:'+str(u)[:12]))
            ev[k]+=1; evkind_by[k].add(s)
    o['sub_evidence']=ev; o['sub_nev']=sorted(nev.items()); o['sub_evidence_students']={k:len(v) for k,v in evkind_by.items()}
    # remaining questions topics
    rq=json.load(open(R+'remaining-questions.json'))
    def topic(q):
        q=q.lower()
        if 'workload' in q or 'hours' in q or 'time' in q: return 'workload/time'
        if 'grad' in q or 'mark' in q or 'exam' in q or 'assess' in q: return 'assessment/grading'
        if 'difficult' in q: return 'difficulty'
        return 'other'
    o['remaining']=Counter(v['status'] for v in rq.values())
    o['remaining_topic']=Counter(topic(v.get('question','')) for v in rq.values() if v['status']=='unresolved')
    o['remaining_gpa']=(sum(1 for s,v in rq.items() if v['status']=='unresolved' and S[s]['gpa']),sum(1 for s,v in rq.items() if v['status']=='unresolved' and not S[s]['gpa']))
    # experience messages: sent with share
    sent=[r for r in rows if r[2]=='sent']
    kinds=Counter(); chan=Counter()
    for r in sent:
        p=json.loads(r[4]); kinds[p.get('kind') or p.get('purpose') or '?']+=1; chan[p.get('channel') or p.get('mode') or '?']+=1
    o['sent_kinds']=kinds; o['sent_chan']=chan
    o['sent_keys']=list(json.loads(sent[0][4]).keys())
    # network: contacts
    deg=[];rel=Counter()
    for s in S:
        st=json.loads(c.execute('select state from snapshots where actor=? order by t,event limit 1',(s,)).fetchone()[0])
        deg.append(len(st['contacts'])); rel.update(st['relationship_type'].values())
        if s=='S01': o['holder_keys']=[k for k in st if 'exper' in k or 'share' in k or 'relay' in k]
    o['deg']=Counter(deg); o['rel']=rel; o['edges']=sum(deg)
    # hourly activity
    act=defaultdict(Counter)
    for i,t,k,a_,p in rows:
        if k in('sent','read','document_read','appraise'): act[k][t//1440]+=1
    o['act_by_day']={k:dict(sorted(v.items())) for k,v in act.items()}
    # first action
    OUT[y]=o
    print('==== Y',y)
    for k,v in o.items(): print(k,v)
json.dump({y:{k:(dict(v) if isinstance(v,Counter) else v) for k,v in o.items()} for y,o in OUT.items()},open('/tmp/claude-0/s/918753236982/scratchpad/work/stats4.json','w'),default=str,indent=1)
