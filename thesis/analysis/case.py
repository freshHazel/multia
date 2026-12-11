import json,sqlite3,sys
B='/tmp/claude-0/s/918753236982/scratchpad/r1304/survey-gpa-v4-2ed693e/release-paired-r1/artifacts/fmp-peer-choice-3/'
run,s=sys.argv[1],sys.argv[2]
d=json.load(open(B+run+'/decision-trajectories.json'))[s]
c=sqlite3.connect(B+run+'/study.sqlite')
q={r[0]:r for r in c.execute('select id,t,kind,actor,payload from queue')}
def tm(m): return 'D%d %02d:%02d'%(m//1440,(m%1440)//60,m%60)
prev=None
for e in d:
    r=e.get('response') or {}; ea=e.get('executed_action') or {}
    st=e['stage']
    show = st in('private_opening','private_reconsideration','document_read') or ea.get('action')=='submit' or e.get('private_leaning')!=prev
    if st=='read':
        pl=json.loads(q[e['event']][4]); m=q.get(int(pl['message'])) if str(pl.get('message','')).isdigit() else None
        if m:
            mp=json.loads(m[4]); print(tm(e['minute']),e['event'],'READ from',m[3],'msg',m[0],':',(mp.get('text') or mp.get('body') or str(mp))[:300])
    if show:
        print(tm(e['minute']),e['event'],st,'lean=',e.get('private_leaning'),json.dumps({k:r.get(k) for k in('action','course','alternative','reason','leaning','judgment') if r.get(k)},ensure_ascii=False)[:600])
    prev=e.get('private_leaning')
    if ea.get('action')=='submit': break
