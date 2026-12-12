"""Parametric virtual-data generator for course choice (teaching version).
All outputs are virtual. Mechanisms: profile, memory, reflection, communication, decision."""
import random, json, math, sys, copy
from collections import Counter, defaultdict
COURSES=['C01','C02','C03','C04']
NAMES={'C01':'Data Practice','C02':'Software Design','C03':'Intelligent Systems','C04':'Interaction Research'}
P=dict(  # generator parameters (documented in the thesis)
 seed=2026, n=30, gpa_first={2:18,3:21}, interest_led=6,
 mark_base={'C01':69,'C02':78,'C03':67,'C04':70}, mark_jitter=4,
 true_load={'C01':0.55,'C02':0.85,'C03':0.60,'C04':0.40},    # hidden workload (0 light – 1 heavy)
 true_pred={'C01':0.55,'C02':0.45,'C03':0.65,'C04':0.70},    # predictability of marking
 prior_load=0.5, prior_pred={'C01':0.55,'C02':0.65,'C03':0.60,'C04':0.55},
 noise=0.035, holders=12, reply_slots=12, encounter_rate=0.25,
 accept_gain=0.6, excerpt_gain=0.25, advice_gain=0.9, advice_load_boost=0.35,
 submit_margin=0.045, review_prob=0.55, read_prob=0.12, y3_question_factor=1.6, y3_gpa_margin_factor=1.8)
def mk(year,seed):
    r=random.Random(seed*10+year)
    S=[]
    ids=[f'S{i+1:02d}' for i in range(P['n'])]
    order=ids[:]; random.Random(seed).shuffle(order)
    interest=set(order[:P['interest_led']]); practical=order[P['interest_led']:]
    gpa=set(practical[:P['gpa_first'][year]])
    for i,sid in enumerate(ids):
        rr=random.Random(seed*1000+i)  # same base traits in both cohorts
        kind='interest' if sid in interest else ('gpa' if sid in gpa else 'practical')
        topic=rr.choice(COURSES)
        est={c:P['mark_base'][c]+rr.randint(-P['mark_jitter'],P['mark_jitter']) for c in COURSES}
        w=dict(grade=rr.uniform(.25,.5),interest=rr.uniform(.2,.5),pred=rr.uniform(.2,.5),load=rr.uniform(.2,.5))
        if kind=='gpa': w['grade']=rr.uniform(.85,.99); w['pred']=rr.uniform(.4,.7)
        if kind=='interest': w['interest']=rr.uniform(.85,.99)
        if kind=='practical': w['load']=rr.uniform(.6,.85)
        friends=rr.sample([x for x in ids if x!=sid],rr.choice([0,1,2,2,3,3,3,4,4,5]))
        S.append(dict(id=sid,kind=kind,topic=topic,est=est,w=w,friends=friends,openness=rr.uniform(.25,.9),
                      share=rr.choices(['friends','asked','private','proactive'],[48,13,10,3])[0],noise={c:rr.gauss(0,P['noise']) for c in COURSES}))
    holders=sorted(random.Random(seed+7).sample(ids,P['holders']))
    return S,holders
def util(s,B,c,boost=0.0):
    w=s['w']; return (w['grade']*(s['est'][c]-60)/20 + w['interest']*(1.0 if s['topic']==c else 0.3)
                      + w['pred']*B[c]['pred'] - (w['load']+boost)*B[c]['load'] + s['noise'][c])
def ranked(s,B,boost=0.0):
    u={c:util(s,B,c,boost) for c in COURSES}; o=sorted(COURSES,key=lambda c:-u[c]); return o,u[o[0]]-u[o[1]]
def init_beliefs():
    return {c:dict(load=P['prior_load'],pred=P['prior_pred'][c]) for c in COURSES}
def simulate(year,cond='natural',recall=True,review=True,seed=P['seed']):
    S,holders=mk(year,seed); r=random.Random(seed*7+year*3+{'natural':0,'independent':1}[cond])
    B={s['id']:init_beliefs() for s in S}; mem={s['id']:[] for s in S}; ev=Counter(); evs=defaultdict(set)
    stance=Counter(); byday=defaultdict(Counter); updates=defaultdict(int); reviews=Counter(); opening={}; decided={}; day={}; revlean={}
    for s in S: opening[s['id']]=ranked(s,B[s['id']])[0][0]
    # relayed experiences: each holder knows true load or pred of one course
    exp={h:(random.Random(seed+int(h[1:])).choice(COURSES),random.Random(seed+int(h[1:])*3).choice(['load','pred'])) for h in holders}
    group=[]
    for d in range(6):
        for s in S:
            sid=s['id']
            if sid in decided: continue
            # handbook consultation (Day 0 mostly): confirms predictability prior partially
            if d==0 or r.random()<0.05:
                c=r.choice(COURSES); mem[sid].append(('handbook',c,'pred')); ev['handbook']+=1; evs['handbook'].add(sid); byday['handbook'][d]+=1
                st=r.choices(['accept','partly','uncertain'],[.45,.25,.30])[0]; stance[st]+=1; ev['appraise']+=1; evs['appraise'].add(sid)
                if st in('accept','partly'):
                    B[sid][c]['pred']+=0.5*(P['true_pred'][c]-B[sid][c]['pred']); updates[sid]+=1
            if cond=='natural':
                # questions to friends
                qf=P['y3_question_factor'] if year==3 else 1.0
                if s['friends'] and r.random()<min(0.95,qf*{0:0.55,1:0.35}.get(d,0.12)):
                    f=r.choice(s['friends']); ev['sent']+=1; evs['sent'].add(sid); byday['sent'][d]+=1
                    if r.random()<0.6: ev['read']+=1; evs['read'].add(f); stance['uncertain']+=1; ev['appraise']+=1
                # holders share relayed experience on Day 0/1
                if sid in holders and d<=1 and sid not in [g[0] for g in group]:
                    group.append((sid,)+exp[sid]); ev['sent']+=1; ev['experience']+=1; evs['sent'].add(sid); byday['sent'][d]+=1
        if cond=='natural':
            for s in S:
                sid=s['id']
                if sid in decided: continue
                for g in group:
                    if (sid,g) in mem.get('_seen',set()): continue
                    if r.random()<P['read_prob']:
                        mem.setdefault('_seen',set()).add((sid,g)); h,c,dim=g
                        mem[sid].append(('relayed',c,dim)); ev['read']+=1; evs['read'].add(sid); ev['appraise']+=1; byday['read'][d]+=1
                        st=r.choices(['accept','partly','uncertain','reject'],[s['openness']*.6,.2,.25,.05])[0]; stance[st]+=1
                        if st in('accept','partly'):
                            tv=P['true_load'][c] if dim=='load' else P['true_pred'][c]
                            B[sid][c][dim]+=P['accept_gain']*(tv-B[sid][c][dim]); updates[sid]+=1; ev['relayed_update']+=1
        # decisions from Day 2
        for s in S:
            sid=s['id']
            if sid in decided or d<2: continue
            Bd=B[sid] if recall else {c:dict(load=P['prior_load'] if not any(m[1]==c and m[2]=='load' and m[0]!='handbook' for m in mem[sid][-2:]) else B[sid][c]['load'],pred=B[sid][c]['pred']) for c in COURSES}
            o,m=ranked(s,Bd)
            thr=P['submit_margin']*(P['y3_gpa_margin_factor'] if (year==3 and s['kind']=='gpa') else 1.0)
            if m>thr or d==5 or (not review and d>=2 and r.random()<0.7):
                decided[sid]=o[0]; day[sid]=d
            elif review and r.random()<(P['review_prob'] if cond=='natural' else 0.9):
                reviews[sid]+=1; revlean[sid]=o[0]; byday['review'][d]+=1
                # review: re-read memory, slight consolidation toward current leaning
                s['noise'][o[0]]+=0.01
    out=[]
    for s in S:
        sid=s['id']; ch=decided[sid]
        load_known=any(m[1]==ch and m[2]=='load' for m in mem[sid] if m[0]!='handbook')
        cited=min(4,len({(m[0],m[1]) for m in mem[sid] if m[1]==ch}))
        out.append(dict(id=sid,kind=s['kind'],opening=opening[sid],final=ch,day=day[sid],updates=updates[sid],reviews=reviews[sid],
                        review_lean=revlean.get(sid),cited=cited,unresolved=not load_known,nread=len(mem[sid]),topic=s['topic'],top_mark=max(s['est'],key=s['est'].get),est=s['est']))
    return dict(students=out,byday={k:[v.get(i,0) for i in range(6)] for k,v in byday.items()},friends={s['id']:s['friends'] for s in S},kinds={s['id']:s['kind'] for s in S},events=dict(ev),event_students={k:len(v) for k,v in evs.items()},stance=dict(stance),holders=holders,group=len(group),
                reviews=sum(reviews.values()),review_students=len(reviews),updates=sum(updates.values()),update_students=sum(1 for v in updates.values() if v))
def senior(year,seed=P['seed']):
    """Three arms for 12 randomly drawn recipients, from the Day-2 natural checkpoint."""
    S,holders=mk(year,seed); nat=simulate(year,'natural',seed=seed)
    rec=sorted(random.Random(seed+42).sample([s['id'] for s in S],P['reply_slots']))
    res=[]
    for s in S:
        if s['id'] not in rec: continue
        B=init_beliefs()
        natrow=next(x for x in nat['students'] if x['id']==s['id']); nr=natrow['final']
        o0,_=ranked(s,B)
        arms={'no_reply':nr}
        B1=copy.deepcopy(B)
        for c in COURSES: B1[c]['load']+=P['excerpt_gain']*(P['true_load'][c]-B1[c]['load']); B1[c]['pred']+=P['excerpt_gain']*(P['true_pred'][c]-B1[c]['pred'])
        o1,m1=ranked(s,B1); arms['excerpts']=o1[0] if m1>P['submit_margin']*2 else nr
        B2=copy.deepcopy(B)
        for c in COURSES: B2[c]['load']+=P['advice_gain']*(P['true_load'][c]-B2[c]['load']); B2[c]['pred']+=P['advice_gain']*(P['true_pred'][c]-B2[c]['pred'])
        boost=P['advice_load_boost'] if s['kind']=='gpa' else 0.1
        arms['advice']=ranked(s,B2,boost)[0][0]
        # unresolved: no reply keeps the natural-condition status; excerpts resolve it only when they settle the
        # comparison (margin above twice the submission threshold); advice always answers the question asked.
        res.append(dict(id=s['id'],kind=s['kind'],opening=natrow['opening'],**arms,
                        unresolved={'no_reply':natrow['unresolved'],'excerpts':natrow['unresolved'] and m1<=P['submit_margin']*2,'advice':False}))
    return dict(recipients=rec,rows=res)
if __name__=='__main__':
    for y in (2,3):
        n=simulate(y); c=Counter(x['final'] for x in n['students']); o=Counter(x['opening'] for x in n['students'])
        print(y,'open',[o[k] for k in COURSES],'final',[c[k] for k in COURSES],'dev',sum(x['final']!=x['opening'] for x in n['students']),'days',Counter(x['day'] for x in n['students']))
        i=simulate(y,'independent'); ci=Counter(x['final'] for x in i['students'])
        print('  indep',[ci[k] for k in COURSES],'pdiff',sum(a['final']!=b['final'] for a,b in zip(n['students'],i['students'])),'days',Counter(x['day'] for x in i['students']),'rev',i['reviews'],n['reviews'])
        sr=senior(y); print('  senior',[(r['id'],r['opening'],r['no_reply'],r['excerpts'],r['advice']) for r in sr['rows']])
