"""Re-run the scheduler offline using exactly the captured decisions and model inputs."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.peer_choice.__main__ import load
from backend.peer_choice.engine import Study, digest
from backend.peer_choice.report import audit_run

def verify(data, graph_direct=False):
    cfg=data['config']
    audit=audit_run(data)
    if not audit['validation']['passed']:raise ValueError(audit['validation']['errors'])
    expected={}
    for call in data['calls']:
        key=digest(call['usage']['request_context'])
        expected.setdefault(key,[]).append(call)
    # Cached calls with identical input must retain their original occurrence order.
    consumed=Counter()
    def captured(request):
        key=digest(request)
        idx=consumed[key];consumed[key]+=1
        c=expected[key][idx]
        return c['response'],c['usage'],c['seconds']
    opening=None
    if cfg['stage']=='isolation':
        opening={s['actor']:s['state'] for s in data['snapshots'] if s['event']==1}
        if digest(opening)!=cfg['opening_hash']:raise ValueError('unmatched opening')
    run=Study(':memory:',dict(cfg, advice_mode='direct') if graph_direct else cfg)
    try:
        run.initialize(opening)
        if data['status']=='pilot_prefix':
            with ThreadPoolExecutor(max_workers=1) as pool:
                while run.db.execute('select count(*) from queue where done').fetchone()[0]<len(data['events']):
                    if not run.step_batch(captured,pool):raise ValueError('prefix extends past the queue')
            replay=run.export()
            keys=('events','snapshots','calls')
        else:
            replay=run.execute(captured,1)
            keys=('events','snapshots','calls','status')
        for key in keys:
            if data[key]!=replay[key]:raise ValueError('Offline reproduction differs: '+key)
    finally:run.db.close()
    return {'events':len(data['events']),'calls':len(data['calls']),'fully_reproduced':True}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('run_id',nargs='?');p.add_argument('--pilot-prefix',type=Path);p.add_argument('--graph-archive',type=Path)
    args=p.parse_args()
    if args.graph_archive:
        data=json.loads(args.graph_archive.read_text())
        h=data.pop('payload_sha256')
        if digest(data)!=h:raise ValueError('invalid archive checksum')
    elif args.pilot_prefix:
        data=json.loads(args.pilot_prefix.read_text())
        h=data.pop('payload_sha256')
        if digest(data)!=h or data['status']!='pilot_prefix':raise ValueError('invalid prefix')
    else:data=load(args.run_id)
    print(json.dumps(verify(data, graph_direct=bool(args.graph_archive))))
