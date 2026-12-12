import json, sys
from collections import Counter
from math import comb
sys.path.insert(0,'.')
import vgen as V
C=V.COURSES
def mc(b,c):
    n=b+c;k=min(b,c);return round(min(1,2*sum(comb(n,i) for i in range(k+1))/2**n),3) if n else 1.0
def dist(rows,key): c=Counter(r[key] for r in rows); return [c[k] for k in C]
OUT={'params':{k:v for k,v in V.P.items()}}
for y in (2,3):
    o={}
    runs={'natural':V.simulate(y),'independent':V.simulate(y,'independent'),'A1':V.simulate(y,review=False),'A2':V.simulate(y,recall=False)}
    nat=runs['natural']['students']
    for name,R in runs.items():
        st=R['students']
        dev=[(s['id'],s['opening'],s['final'],s['kind']) for s in st if s['final']!=s['opening']]
        pd=[(a['id'],a['final'],b['final']) for a,b in zip(nat,st) if a['final']!=b['final']]
        dn={s['id'] for s in nat if s['final']!=s['opening']}; dc={s['id'] for s in st if s['final']!=s['opening']}
        gpa=[s for s in st if s['kind']=='gpa']; oth=[s for s in st if s['kind']!='gpa']
        o[name]=dict(opening=dist(st,'opening'),final=dist(st,'final'),dev=dev,paired=pd,mcnemar=mc(len(dc-dn),len(dn-dc)),
          days=[sum(1 for s in st if s['day']==d) for d in (2,3,4,5)],late=[s['id'] for s in st if s['day']>=3],late_gpa=sum(1 for s in st if s['day']>=3 and s['kind']=='gpa'),
          events=R['events'],byday=R.get('byday',{}),students=st,event_students=R['event_students'],stance=R['stance'],reviews=R['reviews'],review_students=R['review_students'],
          updates=R['updates'],update_students=R['update_students'],group=R['group'],
          gpa_top=sum(1 for s in gpa if s['final']==s['top_mark']),n_gpa=len(gpa),oth_top=sum(1 for s in oth if s['final']==s['top_mark']),n_oth=len(oth),
          cited_any=sum(1 for s in st if s['cited']>0),cited2=sum(1 for s in st if s['cited']>=2),cited_dist=[sum(1 for s in st if s['cited']==k) for k in range(5)],
          unresolved=sum(1 for s in st if s['unresolved']),unresolved_gpa=sum(1 for s in st if s['unresolved'] and s['kind']=='gpa'),
          interest_kept=sum(1 for s in st if s['kind']=='interest' and s['final']==s['opening']),
          review_match=sum(1 for s in st if s['review_lean'] and s['review_lean']==s['final']),review_n=sum(1 for s in st if s['review_lean']),
          moves=dict(Counter(f"{a}→{b}" for _,a,b,_ in dev)))
    sr=V.senior(y); rows=sr['rows']
    def pair(a,b): return [(r['id'],r[b],r[a]) for r in rows if r[a]!=r[b]]
    def new(a): return [r['id'] for r in rows if r['no_reply']==r['opening'] and r[a]!=r['opening']]
    def devset(a): return {r['id'] for r in rows if r[a]!=r['opening']}
    o['senior']=dict(recipients=sr['recipients'],rows=rows,gpa_recipients=sum(1 for r in rows if r['kind']=='gpa'),
        diff_ex_nr=pair('excerpts','no_reply'),diff_ad_nr=pair('advice','no_reply'),diff_ad_ex=pair('advice','excerpts'),
        new_ex=new('excerpts'),new_ad=new('advice'),
        p_ad_nr=mc(len(devset('advice')-devset('no_reply')),len(devset('no_reply')-devset('advice'))),
        p_ad_ex=mc(len(devset('advice')-devset('excerpts')),len(devset('excerpts')-devset('advice'))),
        dev=[len(devset(a)) for a in ('no_reply','excerpts','advice')],
        unres=[sum(1 for r in rows if r['unresolved'][a]) for a in ('no_reply','excerpts','advice')],
        gpa_new=sum(1 for r in rows if r['id'] in new('advice') and r['kind']=='gpa'),
        moves=dict(Counter(f"{b}→{a}" for _,b,a in pair('advice','no_reply'))))
    o['kinds']=dict(Counter(s['kind'] for s in nat)); o['friends']=runs['natural']['friends']; o['kindmap']=runs['natural']['kinds']; o['holders']=runs['natural']['holders']
    OUT[y]=o
json.dump(OUT,open('vstats.json','w'),indent=1)
for y in (2,3):
    o=OUT[y]; n=o['natural']
    print('Y',y,'open',n['opening'],'final',n['final'],'dev',n['dev'],'days',n['days'],'late gpa',n['late_gpa'],'gpa_top',n['gpa_top'],n['n_gpa'],'oth',n['oth_top'],n['n_oth'])
    print('  events',n['events'],n['event_students'],'stance',n['stance'],'rev',n['reviews'],n['review_students'],'match',n['review_match'],n['review_n'],'upd',n['updates'],n['update_students'],'cited',n['cited_any'],n['cited2'],'unres',n['unresolved'],n['unresolved_gpa'],'kept interest',n['interest_kept'])
    for k in ('independent','A1','A2'): x=o[k]; print(' ',k,'final',x['final'],'dev',len(x['dev']),'pd',x['paired'],'p',x['mcnemar'],'days',x['days'],'rev',x['reviews'],x['review_students'],'upd',x['updates'],'hb',x['events'].get('handbook'),'app',x['events'].get('appraise'),'sent',x['events'].get('sent',0),'unres',x['unresolved'],'cited',x['cited_any'])
    s=o['senior']; print('  senior rec',s['recipients'],'gpa',s['gpa_recipients'],'ex-nr',len(s['diff_ex_nr']),'ad-nr',len(s['diff_ad_nr']),'ad-ex',len(s['diff_ad_ex']),'new ex',len(s['new_ex']),'new ad',len(s['new_ad']),s['new_ad'],'p',s['p_ad_nr'],s['p_ad_ex'],'dev',s['dev'],'unres',s['unres'],'gpa new',s['gpa_new'],s['moves'])
