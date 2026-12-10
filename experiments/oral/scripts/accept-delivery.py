"""Evaluate delivery evidence without inference. Never treat a pilot as a formal run."""
import argparse
import csv
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT);sys.path.insert(0,str(ROOT))
from backend.peer_choice import VERSION
from backend.peer_choice.__main__ import load
from backend.peer_choice.gates import REGISTRY, mechanism
from backend.peer_choice.report import audit_run
from scripts.compare_pair import compare_v2

D=Path('FINAL_DELIVERY');A=Path('artifacts')/VERSION
ids=['local6-five-day-s42','hpc6-five-day-s42','natural30-required-deadline-five-day-s42','control30-required-deadline-five-day-s42']
def read(p):return json.loads(p.read_text()) if p.is_file() else {}
def filehash(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def valid_run(rid):
    if not (A/rid/'run.json').exists():return None
    d=load(rid)
    if d['status']!='complete' or not audit_run(d)['validation']['passed']:return None
    if d['config']['stage']!='isolation' and not mechanism(d)['passed']:return None
    return d
def inspected(path,rid):
    m=read(path/'inspection.json')
    return m.get('run_id')==rid and len(m.get('sections',[]))==9 and m.get('offline') and all((path/(s+'.png')).is_file() for s in m['sections'])
def evaluate():
    evidence={}
    for rid in ids:
        p=A/rid
        if (p/'run.json').exists():
            d=load(rid);evidence[rid]=dict(status=d['status'],calls=len(d['calls']),events=len(d['events']),
                 job=d['config'].get('hardware_job_id'),sha256=d['payload_sha256'])
        else:
            receipt=A/'.jobs'/(rid+'.job')
            job=receipt.read_text().strip() if receipt.exists() else None
            evidence[rid]=dict(status='IN_PROGRESS' if (p/'study.sqlite').exists() else 'SUBMITTED' if job else 'NOT RUN',job=job)
    prefix=A/'engineering-prefix'
    proof=read(prefix/'validation.json')
    local_ok=False
    if proof.get('fully_reproduced') and (prefix/'observations.json').exists():
        d=read(prefix/'observations.json');h=d.pop('payload_sha256')
        from backend.peer_choice.engine import digest
        local_ok=(digest(d)==h and d['status']=='pilot_prefix' and d['config']['count']==6
                  and d['config']['revision']==REGISTRY['local_revision'] and d['config']['stage']=='pilot'
                  and mechanism(d)['passed'] and audit_run(d)['validation']['passed']
                  and len(d['calls'])==proof['calls'] and inspected(D/'screenshots/local6-prefix',ids[0]))
    pilot=valid_run(ids[1]);network=valid_run(ids[2]);isolation=valid_run(ids[3])
    pair=compare_v2(network,isolation) if network and isolation else {}
    official=bool(pair and all(d['config'].get('require_deadline_choice') is True and d['config']['count']==30 and d['config']['days']==5 and
        d['config']['revision']==REGISTRY['revision'] and d['config']['hardware_job_id'] for d in (network,isolation)))
    review=read(Path('research/reports/semantic-review.json'))
    reviewed=bool(network and review.get('reviewed_by_human') is True and review.get('run_id')==ids[2]
                  and review.get('payload_sha256')==network['payload_sha256'])
    qa=read(D/'engineering-tests.json')
    checks={
        'G0':((D/'AUDIT.md').is_file() and (D/'PROJECT_ARCHIVE_AND_RECOVERY.md').is_file(),'AUDIT.md, PROJECT_ARCHIVE_AND_RECOVERY.md'),
        'G1':((Path('docs/peer-choice-30/scenario.json').exists() and REGISTRY['population']==30 and REGISTRY['days']==5),'docs/peer-choice-30/scenario.json, backend/peer_choice/experiment_registry.json'),
        'G2':(qa.get('python_passed',0)>=79 and qa.get('frontend_passed',0)>=6 and qa.get('production_build') is True,'engineering-tests.json, VALIDATION_REPORT.md'),
        'G3':(bool(local_ok and pilot and inspected(D/'screenshots'/ids[1],ids[1])),'engineering-prefix/validation.json, both pilot packages and replay inspections'),
        'G4':(official,'natural and isolation run.json, shared t0 hash, mechanism checks'),
        'G5':(bool(official and all(inspected(D/'screenshots'/r,r) and read(A/r/'offline-verification.json').get('fully_reproduced') for r in ids[2:])),'formal screenshots, offline-verification.json'),
        'G6':(bool(official and all((Path('research/reports')/s).is_file() for s in ('RQ1_initial_decisions.md','RQ2_communication_process.md','RQ3_evidence_and_judgement.md','RQ4_paired_comparison.md','RESULTS_AND_DISCUSSION.md','LIMITATIONS_AND_THREATS.md')) and
                 len(list(Path('research/figures').glob('*.svg')))>=8 and reviewed),'research/tables, figures, cases, reports and human semantic review'),
        'G7':(bool(official and (D/'DEFENSE_MATERIALS/15分钟演示.md').is_file() and (D/'DEMO_GUIDE.md').is_file() and (D/'formal_run_manifest.csv').is_file()),'DEFENSE_MATERIALS, DEMO_GUIDE.md, formal_run_manifest.csv'),
        'G8':(bool(official and qa.get('tested_after_import') and (D/'CLEANUP_MANIFEST.csv').is_file()),'CLEANUP_MANIFEST.csv, post-import regression')
    }
    block=read(D/'external-blocker.json')
    if block and not pilot and block.get('active'):status='BLOCKED'
    elif any(e['status']=='BLOCKED_MECHANISM' for e in evidence.values()):status='BLOCKED_MECHANISM'
    else:status='DONE' if all(v[0] for v in checks.values()) else 'IN_PROGRESS'
    return dict(status=status,protocol=VERSION,local_chain_verified=local_ok,runs=evidence,
                gates={k:{'passed':bool(v[0]),'evidence':v[1]} for k,v in checks.items()},
                blocking_reason=block.get('reason') if status=='BLOCKED' else None,future_work=REGISTRY['future_work'],
                resume='scripts/complete-project resume')
def publish(result):
    (D/'project_status.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    report=['# 30 人新协议交付状态','',f"状态：{result['status']}。",'']
    if result['blocking_reason']:report += [result['blocking_reason'],'']
    for rid,info in result['runs'].items():
        report.append(f"- {rid}：{info['status']}，Slurm {info.get('job') or '—'}。")
    if result['gates']['G4']['passed']:
        paired=read(Path('research/paired.json'))
        if paired:
            report+=['','# 正式配对结果','',
                f"允许同伴交流时，{paired['network']['decided']}/30 人提交，学生发出 {paired['network']['messages']} 条消息。独立选课时，{paired['isolation']['decided']}/30 人提交。",
                '',f"两遍共享的开场 SHA-256 为 `{paired['t0_snapshot_hash']}`。",'',
                f"[交流条件回放](../{A}/{ids[2]}/replay.html) · [独立选课回放](../{A}/{ids[3]}/replay.html) · [逐人对比](../research/reports/RQ4_paired_comparison.md)",
                '', '[研究分析](../research/README.md) · [引文核读](../research/reports/HUMAN_AUDIT_LOG.md) · [答辩演示](DEFENSE_MATERIALS/15分钟演示.md) · [证据索引](EVIDENCE_INDEX.csv)']
    report+=['','已核验的本地开场、证据链与截面复算见 VALIDATION_REPORT.md。正式报告只从通过核验的 30 人配对生成。','','恢复命令：`scripts/complete-project resume`。']
    for gate,check in result['gates'].items():
        report.append(f"- {gate} · {'PASS' if check['passed'] else 'PENDING'} · {check['evidence']}")
    (D/'FINAL_DELIVERY_REPORT.md').write_text('\n'.join(report)+'\n')
    (D/'PROJECT_COMPLETION_CHECKLIST.md').write_text('# 验收清单\n\n'+'\n'.join(
        f"- [{'x' if info['passed'] else ' '}] {g} · {info['evidence']}" for g,info in result['gates'].items())+'\n')
    files=sorted([p for p in D.rglob('*') if p.is_file() and p.name!='EVIDENCE_INDEX.csv']+
                 [p for p in A.rglob('*') if p.is_file() and p.name in ('run.json','manifest.json','observations.json','validation.json','offline-verification.json')])
    files.extend(sorted(p for p in Path('research').rglob('*') if p.is_file()))
    files.extend(p for rid in ids[2:] for p in [A/rid/'replay.html'] if p.is_file())
    with (D/'EVIDENCE_INDEX.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['path','sha256','bytes'])
        for p in files:w.writerow([p.as_posix(),filehash(p),p.stat().st_size])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
    result=evaluate()
    if not args.check:publish(result)
    print(json.dumps(result,ensure_ascii=False,indent=2))
