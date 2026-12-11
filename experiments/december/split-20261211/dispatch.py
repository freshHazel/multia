"""Bounded submitter for one fixed plan, with Slurm receipts and no GPU allocation."""
import fcntl
import json
import os
import subprocess
import time
from pathlib import Path

here=Path(__file__).resolve().parent
joint=here.parent/'joint-e-ablations-20261211'
temp=here.parent/'temperature-reps-20261211'
out=Path('artifacts/fmp-peer-choice-3')
app='/gpfs/work/int/zhiruifan20/fmp-llm/envs/fmp-app-py312/bin/python'
jobs={'pilot3':'3322293','pilot4':'3322295'}
plan={}
for v in (3,4):
    for y in (2,3):
        n=f'N{v}y{y}'
        plan[n]=('N',v,y,[f'pilot{v}'])
for stage in ('P','A1','A2'):
    for v in (4,3):
        for y in (2,3):
            plan[f'{stage}{v}y{y}']=(stage,v,y,[f'N{v}y{y}'])
for y in (2,3):
    plan[f'T1y{y}']=('T1',4,y,[f'N4y{y}'])
plan['T2pairs']=('T2',4,0,['N4y2','N4y3'])

def call(cmd,**kw):
    return subprocess.check_output(cmd,text=True,**kw).strip()

def link_ref(rid,names):
    folder=temp/out/rid
    folder.mkdir(exist_ok=True,parents=True)
    for name in names:
        dest=folder/name
        src=joint/out/rid/name
        if not dest.exists():os.link(src,dest)
        elif not dest.samefile(src):raise ValueError(f'Conflicting reference: {dest}')

def baseline(y):
    rid=f'v4e-y{y}-s42'
    marker=here/f'checked-y{y}'
    if marker.exists():return
    link_ref(rid,['run.json','v4e-quality.json'])
    call([app,'scripts/verify-peer-choice-3.py',rid],cwd=temp)
    call([app,'temperature_report.py','check',str(y)],cwd=temp)
    marker.touch()

def run():
    lock=open(here/'dispatch.lock','a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    log=here/'receipts.json'
    if log.exists():jobs.update(json.loads(log.read_text()))
    blocked=set()
    while True:
        try:
            accounting=call(['sacct','-X','-nP','-j',','.join(jobs.values()),'-o','JobID,State'])
            states={}
            for line in accounting.splitlines():
                jid,state=line.split('|')
                states.setdefault(jid.split('_')[0],[]).append(state.split()[0])
            def done(key):
                ss=states.get(jobs.get(key),[])
                required=5 if key.startswith('T1') else 3 if key=='T2pairs' else 1
                return len(ss)==required and all(s=='COMPLETED' for s in ss)
            def failed(key):
                return key in blocked or any(s.startswith(('FAILED','CANCELLED','TIMEOUT','OUT_OF_MEMORY','NODE_FAIL','DEPENDENCY','DEADLINE','BOOT_FAIL')) for s in states.get(jobs.get(key),[]))
            for key,(stage,v,y,parents) in plan.items():
                if key in jobs or key in blocked:continue
                if any(failed(p) for p in parents):
                    blocked.add(key); print('blocked',key,parents,flush=True);continue
                if not all(p in jobs for p in parents):continue
                if stage.startswith('T') and not all(done(p) for p in parents):continue
                if stage.startswith('T'):
                    for grade in ([y] if y else [2,3]):baseline(grade)
                gpu='gpu3090' if v==3 or key=='T1y2' else 'sat3090'
                qos='4gpus' if gpu=='gpu3090' else 'sat4gpus'
                options=['--array=1-5'] if stage=='T1' else ['--array=1-3'] if stage=='T2' else []
                need=5 if stage=='T1' else 3 if stage=='T2' else 1
                active=call(['squeue','--me','-r','-h','-o','%q']).splitlines()
                if active.count(qos)+need>8:continue
                hours={'N':8,'P':4,'A1':8,'A2':8,'T1':3,'T2':10}[stage]
                cwd=temp if stage.startswith('T') else joint
                # Each stage and each array element gets its own scheduler log.
                pending=[jobs[p] for p in parents if not done(p)]
                dependencies=['--dependency=afterok:'+':'.join(pending)] if pending else []
                cmd=['sbatch','--parsable','-p',gpu,'--qos',qos,'--time',f'{hours}:00:00','-J','split-'+key,
                     '--output',str(here/'%x-%A_%a.log'),'--kill-on-invalid-dep=yes',
                     *dependencies,*options,str(here/'split.sh'),stage,str(v),str(y)]
                r=subprocess.run(cmd,cwd=cwd,text=True,capture_output=True)
                if r.returncode:
                    if 'QOS' in r.stderr or 'AssocMaxSubmit' in r.stderr:continue
                    raise RuntimeError(r.stderr)
                jid=r.stdout.strip().split(';')[0]
                if not jid.isdigit():raise ValueError(r.stdout)
                jobs[key]=jid
                scratch=log.with_suffix('.tmp');scratch.write_text(json.dumps(jobs,indent=2));scratch.replace(log)
                print('submitted',key,jid,flush=True)
            for y in (2,3):
                tag=f'T1y{y}'
                if done(tag) and done(f'P4y{y}') and not (here/f'report-{tag}').exists():
                    link_ref(f'v4e-y{y}-s42-advice-limit12',['study.sqlite','submissions.csv','summary.json'])
                    call([app,'temperature_report.py','advice',str(y)],cwd=temp)
                    (here/f'report-{tag}').touch()
            if done('T2pairs') and all(done(f'P4y{y}') for y in (2,3)) and not (here/'report-T2').exists():
                y=call([app,'temperature_report.py','choose'],cwd=temp)
                link_ref(f'v4e-y{y}-s42-independent',['run.json','v4e-quality.json'])
                call([app,'temperature_report.py','compare',y],cwd=temp)
                (here/'report-T2').touch()
            if all(done(k) or failed(k) for k in plan):return
        except subprocess.CalledProcessError as exc:
            print('command failed',exc,flush=True)
        time.sleep(60)
if __name__=='__main__':run()
