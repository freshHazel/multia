"""Verify the realized pair and capacity assignment, recording actual participation."""
import csv
import json
import random
import sys
from pathlib import Path
from backend.peer_choice.__main__ import load

def check(year):
    rid=f'v4-y{year}-gpa-s42'
    base,control=load(rid),load(rid+'-control')
    assert base['status']==control['status']=='complete'
    assert base['t0_snapshot_hash']==control['config']['opening_hash']==control['t0_snapshot_hash']
    assert not any(e['kind']=='sent' for e in control['events'])
    opening={s['actor']:s['state'] for s in control['snapshots'] if s['event']==1}
    assert len(opening)==30 and sum(s['gpa_first'] for s in opening.values())=={2:18,3:21}[year]
    root=Path('artifacts/fmp-peer-choice-3')
    expected=sorted(random.Random('senior-replies-paired-years-v1:42').sample(sorted(opening),12))
    meta=json.loads((root/(rid+'-advice-limit12')/'summary.json').read_text())['config']
    assert meta['selected']==expected
    with (root/(rid+'-advice-limit12')/'submissions.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==30
    print(json.dumps(dict(year=year,opening_hash=base['t0_snapshot_hash'],eligible_for_reply=expected,
                          actual_recipients=[r['student'] for r in rows if r['received_reply']=='True'])))
if __name__=='__main__': check(int(sys.argv[1]))
