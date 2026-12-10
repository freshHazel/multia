"""Export a transaction-consistent engineering preview, including its exact stopping time."""
import argparse
import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.peer_choice.__main__ import location, write
from backend.peer_choice.engine import Study, digest
from backend.peer_choice.gates import mechanism
from backend.peer_choice.report import audit_run

def capture(rid,output):
    path=location(rid)/'study.sqlite'
    with sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True) as source:
        source.execute('begin')
        cfg=json.loads(source.execute('select config from run').fetchone()[0])
        if cfg['stage']!='pilot':raise ValueError('engineering pilots only')
        run=Study(':memory:',cfg)
        source.backup(run.db)
    try:data=run.export()
    finally:run.db.close()
    data['analysis']=audit_run(data)
    data['mechanism']=mechanism(data)
    data['t0_snapshot_hash']=digest({s['actor']:s['state'] for s in data['snapshots']
        if s['state'].get('private_opening',{}).get('event')==s['event']})
    data['status']='pilot_prefix'
    data['stopping_minute']=data['events'][-1]['t']
    data['payload_sha256']=digest(data)
    write(output,data)
    print(json.dumps(dict(minute=data['stopping_minute'],calls=len(data['calls']),validated=data['analysis']['validation'],
                          chains=data['mechanism']['conversations']),ensure_ascii=False))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('id');p.add_argument('output',type=Path)
    args=p.parse_args();capture(args.id,args.output)
