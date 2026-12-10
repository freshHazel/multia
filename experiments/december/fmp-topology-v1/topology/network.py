"""Paired degree-preserving network intervention on archived private openings."""
import argparse
import copy
import hashlib
import json
import os
import random
import sqlite3
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from feedback import BASE, Study, Transport, digest, encode, readonly, write
from backend.peer_choice import engine

TEXT = 'In C02 I received my written feedback before I started the second design exercise.'
TAG = 'feedback before i started the second design exercise'
ARMS = ('within', 'across')


def openings(archive):
    with readonly(archive) as db:
        raw, cards = db.execute('select config,courses from run').fetchone()
        cfg = json.loads(raw)
        assert cfg['appraisal_code_commit']==BASE and cfg['seed']==42 and cfg['count']==30
        states = {actor:json.loads(raw) for actor,raw in db.execute("""
            select s.actor,s.state from snapshots s join queue q on q.id=s.event
            where q.kind='private_opening' and q.actor=s.actor and
            json_extract(s.state,'$.private_opening.event')=q.id""")}
    assert len(states)==30 and not any(s.get('choice') for s in states.values())
    return cfg,json.loads(cards),states


def make_graph(states, circles, protected, arm, seed):
    graph={(a,b):w for a,s in states.items() for b,w in s['contacts'].items()}
    groups={w:sorted(edge for edge,v in graph.items() if v==w and edge not in protected)
            for w in sorted(set(graph.values()))}
    rng=random.Random(seed)
    for _ in range(30000):
        pool=rng.choice(list(groups.values()))
        if len(pool)<2:
            continue
        i,j=rng.sample(range(len(pool)),2)
        a,b=pool[i]
        c,d=pool[j]
        if a==d or c==b or (a,d) in graph or (c,b) in graph:
            continue
        change=(int(circles[a]!=circles[d])+int(circles[c]!=circles[b])
                -int(circles[a]!=circles[b])-int(circles[c]!=circles[d]))
        if change==0 or (change>0)!=(arm=='across'):
            continue
        graph[a,d]=graph.pop((a,b))
        graph[c,b]=graph.pop((c,d))
        pool[i],pool[j]=(a,d),(c,b)
    return graph


def signature(graph):
    return [Counter((e[i],w) for e,w in graph.items()) for i in (0,1)]


def design(archive,seed):
    cfg,cards,states=openings(archive)
    ids=sorted(states)
    random.Random(20261209).shuffle(ids)
    circles={a:i//10 for i,a in enumerate(ids)}
    source=next(a for a in sorted(states) if states[a]['contacts'] and any(
        v['course']=='C02' and v['source_type']=='firsthand' for v in states[a]['seen'].values()))
    target=sorted(states[source]['contacts'])[0]
    original={(a,b):w for a,s in states.items() for b,w in s['contacts'].items()}
    protected={(a,b) for a,s in states.items() for b in set(s['contact_background'])|set(s['known_intentions'])
               if (a,b) in original}
    protected.add((source,target))
    graph={arm:make_graph(states,circles,protected,arm,seed) for arm in ARMS}
    counts={}
    for arm,g in graph.items():
        assert signature(g)==signature(original)
        assert all(a!=b for a,b in g) and all(g[e]==original[e] for e in protected)
        counts[arm]=sum(circles[a]!=circles[b] for a,b in g)
    assert counts['across']>counts['within']
    plan=dict(seed=seed,opening_hash=digest(states),circle=circles,source=source,
              first_recipient=target,text=TEXT,cross_edges=counts,edges=len(original),
              graphs={arm:sorted((a,b,w) for (a,b),w in g.items()) for arm,g in graph.items()})
    return cfg,cards,states,plan


class NetworkStudy(Study):
    def message(self,actor,t,to,text,parent,channel,state,reply=None):
        super().message(actor,t,to,text,parent,channel,state,reply)
        if actor and TAG in ' '.join(text.lower().split()) and 'c02' in text.lower():
            if actor==self.origin or any(v.get('timing_lineage') for v in state.get('seen',{}).values()):
                mid,raw=self.db.execute("select id,payload from queue where parent=? and kind='sent' order by id desc limit 1",(parent,)).fetchone()
                self.db.execute('update queue set payload=? where id=?',(encode(dict(json.loads(raw),timing_lineage=True)),mid))

    def apply(self,e,s,r,appraisal=None):
        before_choice=s.get('choice')
        fresh_read=e['kind']=='read' and e['payload']['message'] in s['inbox']
        super().apply(e,s,r,appraisal)
        if fresh_read:
            mid=e['payload']['message']
            material=s['seen'].get(str(mid),{})
            if material.get('timing_lineage') and material['read']==e['t']:
                self.db.execute('insert into reads values(?,?,?,?,?)',
                                (e['id'],mid,e['actor'],e['t'],int(not before_choice)))


def initialize(path,config,cards,states,plan,arm):
    frozen=copy.deepcopy(states)
    for a,s in frozen.items():
        s['contacts']={b:w for source,b,w in plan['graphs'][arm] if source==a}
        s['relationship_type']={b:{.3:'weak_tie',.6:'classmate',.9:'close_friend'}[w] for b,w in s['contacts'].items()}
    study=NetworkStudy(path,config)
    study.origin=plan['source']
    # Initialize ordinary network opportunities against the rewired graph.
    with patch.object(engine,'cohort',return_value=(cards,frozen)):
        study.initialize()
    with study.db:
        # The archived openings are already part of the shared initial state.
        study.db.execute("update queue set kind='frozen_opening',done=1 where kind='private_opening'")
        study.db.execute('create table reads(event integer primary key,message integer,actor text,minute integer,before_submission integer)')
        s=frozen[study.origin]
        # Make the common synthetic firsthand account available to its holder.
        s['seen']['timing-experience']=dict(text=TEXT,course='C02',year='previous academic year',origin='synthetic',
            source_type='firsthand',sender=study.origin,root='timing-experience',read=540,timing_lineage=True)
        study.db.execute('update snapshots set state=? where event=1 and actor=?',(encode(s),study.origin))
        study.message(study.origin,540,plan['first_recipient'],TEXT,1,'direct',s)
    return study


def summarize(study):
    choices={a:study.state(a).get('choice') for a in study.actors()}
    assert len(choices)==30 and all(choices.values())
    assert study.db.execute('pragma integrity_check').fetchone()[0]=='ok'
    reads=[dict(r) for r in study.db.execute('select * from reads order by rowid')]
    changes=set()
    for actor,raw in study.db.execute("""select s.actor,s.state from snapshots s join queue q on q.id=s.event
            where q.kind='appraise' and json_extract(s.state,'$.choice') is null
            and json_extract(s.state,'$.last_peer_assessment.event')=q.id"""):
        s=json.loads(raw)
        review=s['last_peer_assessment']
        if s['seen'].get(review['source'],{}).get('timing_lineage') and any(
                c.get('status')=='evaluated_updated' for c in review.get('claims',[])):
            changes.add(actor)
    readers=sorted({r['actor'] for r in reads if r['before_submission'] and r['actor']!=study.origin})
    return dict(read_events=reads,readers_before_submission=readers,attribute_updated=sorted(changes),
                choices=choices,course_counts=dict(Counter(choices.values())),
                changed_from_opening=[a for a in choices if choices[a]!=study.state(a)['private_opening']['course']])


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('archive',type=Path)
    parser.add_argument('seed',type=int,choices=[71,72])
    parser.add_argument('output',type=Path)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    cfg,cards,states,plan=design(args.archive,args.seed)
    args.output.mkdir(parents=True,exist_ok=False)
    write(args.output/'design.json',plan)
    results={}
    for arm in (ARMS if args.seed==71 else reversed(ARMS)):
        config=dict(cfg,run_id=f'topology-{args.seed}-{arm}',hardware_job_id=os.getenv('SLURM_JOB_ID'),
                    endpoint=os.getenv('FMP_ENDPOINT',cfg['endpoint']))
        study=initialize(args.output/(arm+'.sqlite'),config,cards,states,plan,arm)
        try:
            if args.check:
                continue
            assert cfg['revision']==os.environ['FMP_MODEL_REVISION']
            with ThreadPoolExecutor(2) as pool:
                while study.step_batch(Transport(config),pool):
                    pass
            results[arm]=summarize(study)
            write(args.output/(arm+'.json'),results[arm])
        finally:
            study.db.close()
    if results:
        write(args.output/'paired.json',dict(arms=results,different_final_choices=[
            a for a,c in results['within']['choices'].items() if c!=results['across']['choices'][a]]))


if __name__=='__main__':
    main()
