"""Verify all outputs for one version and cohort, preserving failure evidence."""
import csv
import json
import random
import sys
from pathlib import Path
from backend.peer_choice.__main__ import load
version, year = sys.argv[1], int(sys.argv[2])
rid = f'{version}-y{year}-marks71-68-s42'
root = Path('artifacts/fmp-peer-choice-3')
base = load(rid)
summary = {}
for suffix in ('','-independent','-noreview','-norecall'):
    name = rid+suffix
    run = load(name)
    states = {s['actor']:s['state'] for s in run['snapshots']}
    assert run['status']=='complete' and run['analysis']['validation']['passed'], name
    assert len(states)==30 and all(s.get('choice') for s in states.values()), name
    assert run['t0_snapshot_hash']==base['t0_snapshot_hash'], name
    assert bool(run['config'].get('evidence_gate'))==(version=='v4e'), name
    assert bool(run['config'].get('recall_appraisals'))==(suffix!='-norecall'), name
    assert run['config']['scheduled_private_review']==(suffix!='-noreview'), name
    q=json.loads((root/name/'v4e-quality.json').read_text())
    assert q['submitted_students']==30 and q['claim_pass_rate']>=.95, name
    assert q['completed_course_choices']==0 and q['invalid_updates']==0, name
    if version=='v4e':
        assert q['acceptance'], (name,q['acceptance_reasons'])
    summary[name]=dict(opening_hash=run['t0_snapshot_hash'],quality=q)
for suffix in (('-advice','-advice-limit12') if version=='v4' else ('-advice-limit12',)):
    name=rid+suffix
    with (root/name/'submissions.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==30 and len({r['student'] for r in rows})==30
    assert all(r.get(arm) in ('C01','C02','C03','C04') for r in rows for arm in ('no_reply','excerpts','advice'))
    meta=json.loads((root/name/'summary.json').read_text())
    if suffix=='-advice-limit12':
        expected=sorted(random.Random('senior-replies-paired-years-v1:42').sample(sorted(r['student'] for r in rows),12))
        assert meta['config']['selected']==expected
    summary[name]=meta
(root/(rid+'-complete-check.json')).write_text(json.dumps(summary,indent=2)+'\n')
print(rid,'all stages verified')
