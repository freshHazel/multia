"""Run the isolation arm from the exact archived network configuration and opening."""
import hashlib
import json
import os
import sys
from pathlib import Path

from backend.peer_choice.__main__ import write
from backend.peer_choice.engine import Study, digest
from backend.peer_choice.model import Transport
from backend.peer_choice.report import audit_run, publish


def prepare(folder, checkout):
    network = json.loads((folder / 'run.json').read_text())
    checksum = network.pop('payload_sha256')
    cfg = network['config'].copy()
    if digest(network) != checksum or cfg['stage'] != 'network' or network['status'] != 'complete':
        raise ValueError('Incomplete or invalid network baseline')
    if not network['analysis']['validation']['passed'] or not network['mechanism']['passed']:
        raise ValueError('Network baseline did not pass its checks')
    backend = checkout / 'backend'
    shared = 'design population natural peer opportunities request_audit analysis store'.split()
    sources = sorted((backend / 'peer_choice').glob('*.py'))
    sources += [backend / 'interaction' / (k + '.py') for k in shared]
    sources += [backend / 'decision.py', backend / 'domain.py']
    if hashlib.sha256(b''.join(f.read_bytes() for f in sources)).hexdigest() != cfg['code_hash']:
        raise ValueError('Source differs from baseline')
    opening = {s['actor']: s['state'] for s in network['snapshots']
               if s['state'].get('private_opening', {}).get('event') == s['event']}
    if len(opening) != 30 or digest(opening) != network['t0_snapshot_hash']:
        raise ValueError('Incomplete or mismatched private opening')
    cfg.update(stage='isolation', baseline_run=cfg['run_id'], baseline_sha256=checksum,
               opening_hash=digest(opening), run_id=cfg['run_id'] + '-independent')
    return cfg, opening


def main():
    source, out = map(Path, sys.argv[1:])
    cfg, opening = prepare(source, Path.cwd())
    if os.environ['FMP_MODEL_REVISION'] != cfg['revision'] or os.environ['FMP_MODEL'] != cfg['model']:
        raise ValueError('Different model or revision')
    cfg.update(endpoint=os.environ['FMP_ENDPOINT'], hardware_job_id=os.environ['SLURM_JOB_ID'])
    out.mkdir(exist_ok=False, parents=True)
    study = Study(out / 'study.sqlite', cfg)
    try:
        study.initialize(opening)
        data = study.execute(Transport(cfg), cfg['workers'])
    finally:
        study.db.close()
    start = {s['actor']: s['state'] for s in data['snapshots'] if s['event'] == 1}
    if digest(start) != cfg['opening_hash'] or any(e['kind']=='sent' for e in data['events']):
        raise ValueError('Isolation opening or communication check failed')
    data['analysis'] = audit_run(data)
    if data['status'] != 'complete' or not data['analysis']['validation']['passed']:
        raise ValueError('Incomplete isolation run')
    data['t0_snapshot_hash'] = digest(start)
    data['payload_sha256'] = digest(data)
    write(out/'run.json', data)
    write(out/'manifest.json', dict(cfg, status=data['status'], t0_snapshot_hash=digest(start)))
    publish(data, out)


if __name__ == '__main__':
    main()
