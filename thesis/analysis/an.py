import json,sqlite3,csv,sys
from collections import Counter,defaultdict
B='/tmp/claude-0/s/918753236982/scratchpad/r1304/survey-gpa-v4-2ed693e/release-paired-r1/artifacts/fmp-peer-choice-3/'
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
res={}
for y in (2,3):
    nat,cn=load(f'v4-y{y}-gpa-s42'); con,cc=load(f'v4-y{y}-gpa-s42-control')
    res[y]=(nat,con,cn,cc)
    print(f'===== Year {y}')
    print('gpa_first', sum(v['gpa'] for v in nat.values()),'topic_led',sum(v['topic'] for v in nat.values()))
    print('goals',Counter(v['goal'][:90] for v in nat.values()))
    print('opening',sorted(Counter(v['open'] for v in nat.values()).items()), 'ctrl opening same?', all(nat[s]['open']==con[s]['open'] for s in nat))
    for name,R in (('natural',nat),('indep',con)):
        print(name,'final',sorted(Counter(v['sub'] for v in R.values()).items()),
          'dev from opening',[s for s,v in R.items() if v['sub']!=v['open']],
          'subday',sorted(Counter(day(v['subm']) for v in R.values()).items()),
          'stage',Counter(v['substage'] for v in R.values()))
    print('paired diff',[(s,nat[s]['sub'],con[s]['sub']) for s in nat if nat[s]['sub']!=con[s]['sub']])
    # highest estimate course chosen?
    for name,R in (('nat',nat),('ind',con)):
        g=[v for v in R.values() if v['gpa']]; ng=[v for v in R.values() if not v['gpa']]
        hi=lambda v: max(v['est'],key=v['est'].get)
        print(name,'gpa-first choose top-estimate', sum(hi(v)==v['sub'] for v in g),'/',len(g),' others',sum(hi(v)==v['sub'] for v in ng),'/',len(ng))
        print(name,'gpa-first final',sorted(Counter(v['sub'] for v in g).items()),'others',sorted(Counter(v['sub'] for v in ng).items()))
    # process: events before submission in natural
    for name,R,c in (('nat',nat,cn),('ind',con,cc)):
        subkey={s:(v['subm'],v['subev']) for s,v in R.items()}
        rows=c.execute('select id,t,kind,actor,payload from queue').fetchall()
        byid={r[0]:r for r in rows}
        cnt=defaultdict(lambda:[0,set(),0,set()])
        for i,t,k,a,p in rows:
            if a not in subkey: continue
            pre=(t,i)<subkey[a]
            if k=='read':
                pl=json.loads(p); m=byid.get(int(pl.get('message',0))) if str(pl.get('message','')).isdigit() else None
                if m and m[3] in subkey: k='peer_read'
                else: k='other_read'
            if k in('sent','peer_read','document_read','appraise','private_reconsideration','encounter'):
                x=cnt[k]
                if pre: x[0]+=1;x[1].add(a)
                else: x[2]+=1;x[3].add(a)
        for k,x in cnt.items(): print(name,k,'pre',x[0],len(x[1]),'post',x[2],len(x[3]))
    s=json.load(open(B+f'v4-y{y}-gpa-s42/summary.json'))
    print('channels',s['messages_by_channel'],'participants',s['participants'])
json.dump({y:{k:{s:{kk:vv for kk,vv in v.items() if kk!='traj'} for s,v in R.items()} for k,R in (('nat',res[y][0]),('con',res[y][1]))} for y in res},open('/tmp/claude-0/s/918753236982/scratchpad/work/students.json','w'),ensure_ascii=False,indent=1)
