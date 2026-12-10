"""Check local engineering evidence before an individual Slurm stage."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.peer_choice import VERSION
from backend.peer_choice.engine import digest
from backend.peer_choice.gates import REGISTRY, mechanism
from backend.peer_choice.report import audit_run
from backend.peer_choice.__main__ import load

def check(stage):
    root=Path('artifacts')/VERSION
    prefix=root/'engineering-prefix'
    d=json.loads((prefix/'observations.json').read_text())
    h=d.pop('payload_sha256')
    cfg=d['config'];qa=json.loads((prefix/'validation.json').read_text())
    screen=json.loads(Path('FINAL_DELIVERY/screenshots/local6-prefix/inspection.json').read_text())
    if not (h==digest(d) and screen.get('payload_sha256')==h and screen['offline'] and len(screen['sections'])==9
            and cfg['protocol']==VERSION and cfg['count']==6 and cfg['revision']==REGISTRY['local_revision']
            and cfg['registry_hash']==digest(REGISTRY) and qa.get('fully_reproduced') and qa['calls']==len(d['calls'])
            and audit_run(d)['validation']['passed'] and mechanism(d)['passed']):
        raise ValueError('Local six-person smoke, captured replay and viewport evidence required')
    if stage=='pilot':return
    p=load('hpc6-five-day-s42')
    if (p['status']!='complete' or not p['config']['hardware_job_id'] or p['config']['revision']!=REGISTRY['revision']
        or p['config']['stage']!='pilot' or not audit_run(p)['validation']['passed'] or not mechanism(p)['passed']):
        raise ValueError('Current HPC pilot required')
    if stage in ('isolation', 'isolation-required'):
        required = stage == 'isolation-required'
        n=load('natural30-required-deadline-five-day-s42' if required else 'natural30-five-day-s42')
        if bool(n['config'].get('require_deadline_choice')) != required:
            raise ValueError('Deadline policy mismatch')
        if n['config']['stage']!='network' or n['status']!='complete' or not mechanism(n)['passed'] or not audit_run(n)['validation']['passed']:
            raise ValueError('Verified matching natural run required')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('stage',choices=['pilot','network','network-required','isolation','isolation-required'])
    check(parser.parse_args().stage)
