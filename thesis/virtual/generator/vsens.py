import json, copy, importlib
import vgen as V
base=copy.deepcopy(V.P)
def run(y,seed):
    n=V.simulate(y,seed=seed); i=V.simulate(y,'independent',seed=seed); s=V.senior(y,seed=seed)
    C02=sum(1 for x in n['students'] if x['final']=='C02'); pd=sum(1 for a,b in zip(n['students'],i['students']) if a['final']!=b['final'])
    dev=sum(1 for x in n['students'] if x['final']!=x['opening'])
    adv=sum(1 for r in s['rows'] if r['advice']!=r['no_reply']); ex=sum(1 for r in s['rows'] if r['excerpts']!=r['no_reply'])
    unres=sum(1 for x in n['students'] if x['unresolved'])
    return dict(C02=C02,pd=pd,dev=dev,adv=adv,ex=ex,unres=unres)
out={'seeds':{},'mark':{},'advice':{}}
for y in (2,3):
    out['seeds'][y]=[dict(seed=sd,**run(y,sd)) for sd in range(2026,2036)]
for mb in (74,75,76,77,78,79,80):
    V.P['mark_base']['C02']=mb; out['mark'][mb]={y:run(y,base['seed']) for y in (2,3)}
V.P.update(copy.deepcopy(base))
for g in (0.25,0.4,0.55,0.7,0.9):
    V.P['advice_gain']=g; out['advice'][g]={y:run(y,base['seed']) for y in (2,3)}
V.P.update(copy.deepcopy(base))
json.dump(out,open('vsens.json','w'),indent=1)
for y in (2,3):
    S=out['seeds'][y]; print(y,'seeds C02',[s['C02'] for s in S],'pd',[s['pd'] for s in S],'adv',[s['adv'] for s in S],'ex',[s['ex'] for s in S],'dev',[s['dev'] for s in S])
print('mark',{k:(v[2]['C02'],v[3]['C02']) for k,v in out['mark'].items()})
print('advice',{k:(v[2]['adv'],v[3]['adv']) for k,v in out['advice'].items()})
