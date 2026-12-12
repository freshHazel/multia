import json,sqlite3,csv,sys
from collections import Counter,defaultdict
B='/tmp/claude-0/s/918753236982/scratchpad/r4/artifacts/fmp-peer-choice-3/'
def day(m): return m//1440
def load(run):
    d=json.load(open(B+run+'/decision-trajectories.json'))
    c=sqlite3.connect(B+run+'/study.sqlite')
    out={}
    # profiles from first snapshot
    for s in d:
        st=json.loads(c.execute('select state from snapshots where actor=? order by t,event limit 1',(s,)).fetchone()[0])
        op=next((e for e in d[s] if e['stage']=='private_opening'),None)
        sub=next((e for e in d[s] if (e.get('executed_action') or {}).get('action')=='submit'),None)
        out[s]=dict(gpa=st['gpa_first'],goal=st['goal'],topic=st['topic_led'],est=st['personal_grade_estimates'],
          w=st['weights'],open=op['response']['course'] if op else None, alt=op['response'].get('alternative') if op else None,
          sub=sub['executed_action']['course'] if sub else None, subm=sub['minute'] if sub else None, substage=sub['stage'] if sub else None,
          subreason=sub['executed_action'].get('reason') if sub else None, subev=sub['event'] if sub else None, traj=d[s])
    return out,c

import collections
for y in (2,3):
    nat,cn=load(f'v4e-y{y}-s42')
    print('== Y',y,'gpa',sum(v['gpa'] for v in nat.values()))
    print('opening',sorted(Counter(v['open'] for v in nat.values()).items()))
    print('final',sorted(Counter(v['sub'] for v in nat.values()).items()))
    print('dev',[(s,v['open'],v['sub'],v['gpa']) for s,v in nat.items() if v['sub']!=v['open']])
    print('subday',sorted(Counter(v['subm']//1440 for v in nat.values()).items()), Counter(v['substage'] for v in nat.values()))
    hi=lambda v: max(v['est'],key=v['est'].get)
    g=[v for v in nat.values() if v['gpa']]; ng=[v for v in nat.values() if not v['gpa']]
    print('top-est gpa',sum(hi(v)==v['sub'] for v in g),len(g),'others',sum(hi(v)==v['sub'] for v in ng),len(ng))
    print('gpa final',sorted(Counter(v['sub'] for v in g).items()),'others',sorted(Counter(v['sub'] for v in ng).items()))
    subkey={s:(v['subm'],v['subev']) for s,v in nat.items()}
    rows=cn.execute('select id,t,kind,actor,payload from queue').fetchall(); byid={r[0]:r for r in rows}
    cnt=defaultdict(lambda:[0,set(),0,set()])
    for i,t,k,a,p in rows:
        if a not in subkey: continue
        pre=(t,i)<subkey[a]
        if k=='read':
            pl=json.loads(p); m=byid.get(int(pl.get('message',0))) if str(pl.get('message','')).isdigit() else None
            k='peer_read' if (m and m[3] in subkey) else 'other_read'
        if k in('sent','peer_read','document_read','appraise','private_reconsideration','encounter'):
            x=cnt[k]
            if pre: x[0]+=1;x[1].add(a)
            else: x[2]+=1;x[3].add(a)
    for k,x in cnt.items(): print(k,'pre',x[0],len(x[1]),'post',x[2],len(x[3]))
    s=json.load(open(B+f'v4e-y{y}-s42/summary.json')); print('channels',s.get('messages_by_channel'),'participants',s.get('participants'))
    print('events',cn.execute('select count(*) from queue').fetchone(), Counter(r[2] for r in rows).most_common(30))
    json.dump({s:{kk:vv for kk,vv in v.items() if kk!='traj'} for s,v in nat.items()},open(f'/tmp/claude-0/s/918753236982/scratchpad/work/v4e_y{y}.json','w'),ensure_ascii=False,indent=1)
