"""Verify the published bundle's checksum and independently recompute evidence and scores."""
import hashlib
import json
import sys
from pathlib import Path
from .analysis import audit
from .runtime import encode
from .design import VERSION

def verify(path):
    data=json.loads(Path(path).read_text())
    checksum=data.pop('payload_sha256')
    if hashlib.sha256(encode(data).encode()).hexdigest()!=checksum:raise ValueError('bundle checksum mismatch')
    if data['config']['protocol'] not in (VERSION,'fmp-time-natural-2','fmp-time-natural-3','fmp-peer-choice-1','fmp-choice-process-1'):raise ValueError('incompatible protocol')
    result=audit(data)
    if not result['validation']['passed']:raise ValueError(str(result['validation']))
    if data['status']!='complete':raise ValueError('run is incomplete')
    if data['config'].get('task_contract_revision') in (4,5):
        final = {s['actor']:s['state'] for s in data['snapshots']}
        if len(final)!=data['config']['count'] or any(s.get('final_outcome')!='submitted' or not s.get('choice') for s in final.values()):
            raise ValueError('Required-choice run lacks a submission for every student')
    return result

if __name__=='__main__':print(encode(verify(sys.argv[1])))
