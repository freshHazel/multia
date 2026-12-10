"""Export an ordered JSONL event stream linked to one checksummed run."""
import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.peer_choice.__main__ import load, location

def export_events(run_id):
    run=load(run_id)
    target=location(run_id)/'events.jsonl'
    calls={c['event']:c for c in run['calls']}
    with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=target.parent,delete=False) as file:
        temp=Path(file.name)
        for event in run['events']:
            call=calls.get(event['id'])
            record=dict(run_id=run_id,protocol=run['config']['protocol'],payload_sha256=run['payload_sha256'],
                        event_id=event['id'],minute=event['t'],kind=event['kind'],actor=event['actor'],
                        parent=event['parent'],payload=event['payload'],request_hash=call['context_hash'] if call else None)
            file.write(json.dumps(record,ensure_ascii=False,separators=(',',':'))+'\n')
    try:
        with temp.open() as stream:
            for raw,event in zip(stream,run['events'],strict=True):
                row=json.loads(raw)
                if row['event_id']!=event['id'] or row['payload']!=event['payload']:
                    raise ValueError('JSONL export diverges from captured event')
        os.replace(temp,target)
    finally:
        temp.unlink(missing_ok=True)
    return target

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('run_id')
    print(export_events(p.parse_args().run_id))
