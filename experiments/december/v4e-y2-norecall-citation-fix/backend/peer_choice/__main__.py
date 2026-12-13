"""Run a version-isolated study or analyse a saved run."""
import argparse
import subprocess
import sys
import fcntl
import hashlib
import json
import os
import re
import time
import tempfile
from pathlib import Path

from . import VERSION
from .engine import Study, digest, encode
from .model import Transport
from .gates import REGISTRY, mechanism
from .year3 import COHORTS

ROOT=Path('artifacts')/VERSION


def location(run_id):
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}',run_id):
        raise ValueError('Expected a run ID in the versioned output directory')
    path=ROOT/run_id
    if path.resolve().parent!=ROOT.resolve() or path.is_symlink():
        raise ValueError('Invalid output directory')
    return path


def load(run_id):
    d=json.loads((location(run_id)/'run.json').read_text())
    if d.get('config',{}).get('protocol')!=VERSION:raise ValueError('incompatible protocol')
    checksum=d.pop('payload_sha256')
    if digest(d)!=checksum:raise ValueError('invalid run checksum')
    d['payload_sha256']=checksum
    return d


def write(path, obj):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(encode(obj))
    tmp.replace(path)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['pilot','network','isolation','report'])
    parser.add_argument('run_id')
    parser.add_argument('--seed',type=int,default=42)
    parser.add_argument('--baseline')
    parser.add_argument('--no-private-review',action='store_true')
    parser.add_argument('--require-deadline-choice', action='store_true')
    parser.add_argument('--appraisal-v2', action='store_true')
    parser.add_argument('--resume',action='store_true')
    parser.add_argument('--workers',type=int)
    parser.add_argument('--cohort',choices=sorted(COHORTS))
    parser.add_argument('--deliberation-window',action='store_true')
    parser.add_argument('--recall-appraisals', action='store_true', help='Include personally assessed course attributes in later decisions')
    parser.add_argument('--reply-notifications', action='store_true', help='Offer an optional inbox check when someone replies to your question')
    parser.add_argument('--profile-version', type=int, choices=(3,4), default=REGISTRY['profile_version'])
    parser.add_argument('--academic-year', type=int, choices=(2,3))
    parser.add_argument('--peer-experience', choices=('legacy','relayed','mixed'), default='legacy')
    parser.add_argument('--evidence-gate', action='store_true')
    parser.add_argument('--submission-evidence', action='store_true')
    from . import sampling
    sampling.arguments(parser)
    parser.add_argument('--share-opportunity',action='store_true')
    parser.add_argument('--balanced-experience',action='store_true')
    args=parser.parse_args()
    if args.share_opportunity and not args.deliberation_window:
        parser.error('sharing opportunities require a deliberation window')
    params=sampling.settings(args.temperature,args.top_p,args.sampling_seed)
    if args.evidence_gate and not args.appraisal_v2:
        parser.error('--evidence-gate requires --appraisal-v2')
    if args.peer_experience!='legacy' and not args.academic_year:
        parser.error('experience assignment requires an academic year')
    folder=location(args.run_id)
    if args.stage=='report':
        from .report import publish
        publish(load(args.run_id),folder);return
    if args.cohort and args.stage not in ('network','isolation') and not (args.stage=='pilot' and args.evidence_gate):
        parser.error('academic-year cohorts run as a natural network and its matched isolation control')
    if args.cohort and args.academic_year!=COHORTS[args.cohort]['year']:
        parser.error('--cohort requires the matching --academic-year')
    provider=os.getenv('FMP_PROVIDER','ollama')
    if provider not in ('ollama','vllm'):parser.error('unsupported provider')
    if args.stage!='pilot' and (provider!='vllm' or not os.getenv('SLURM_JOB_ID')):
        parser.error('formal runs require the allocated vLLM Slurm environment')
    workers=args.workers or (2 if provider=='vllm' else 1)
    if not 1<=workers<=16:parser.error('invalid concurrency')
    cfg=dict(protocol=VERSION,run_id=args.run_id,stage=args.stage,count=REGISTRY['pilot_size'] if args.stage=='pilot' else REGISTRY['population'],days=REGISTRY['days'],
             seed=args.seed,budget=REGISTRY['budget'],provider=provider,model=os.environ.get('FMP_MODEL','qwen3:8b'),
             revision=os.environ['FMP_MODEL_REVISION'],endpoint=os.getenv('FMP_ENDPOINT','http://127.0.0.1:11434').removesuffix('/v1'),
             workers=workers)
    backend=Path(__file__).parents[1]
    shared=['design','population','natural','peer','opportunities','request_audit','analysis','store']
    sources=sorted(Path(__file__).parent.glob('*.py'))+[backend/'interaction'/(k+'.py') for k in shared]+[backend/'decision.py',backend/'domain.py']
    cfg['code_hash']=hashlib.sha256(b''.join(p.read_bytes() for p in sources)).hexdigest()
    cfg['registry_hash']=digest(REGISTRY)
    cfg['prompt_hash']=hashlib.sha256(Path(__file__).with_name('model.py').read_bytes()).hexdigest()
    cfg['profile_version']=args.profile_version
    cfg['personal_calendar']=REGISTRY['personal_calendar']
    cfg['pair_id']=f"{VERSION}-profiles{cfg['profile_version']}-s{args.seed}"
    for enabled,key,suffix in [(args.share_opportunity,'share_opportunity','-share'),
                               (args.balanced_experience,'balanced_experience','-balanced')]:
        if enabled:
            cfg[key]=True
            cfg['pair_id']+=suffix
    if args.evidence_gate:
        cfg['evidence_gate']=True
        cfg['pair_id']+='-evidence-gate'
    if args.peer_experience!='legacy':
        cfg['peer_experience']=args.peer_experience
        cfg['pair_id']+='-'+args.peer_experience
    if args.submission_evidence:
        cfg['submission_evidence']=True
        cfg['submission_citation_revision']=2
        cfg['pair_id']+='-subev'
    if args.deliberation_window:
        if not args.require_deadline_choice:
            parser.error('the deliberation window requires a mandatory deadline choice')
        cfg.update(REGISTRY['deliberation'])
        cfg['pair_id']+='-deliberation'
    if args.recall_appraisals:
        if not (args.deliberation_window and args.appraisal_v2):
            parser.error('appraisal recall requires the deliberation window and appraisal v2')
        cfg['recall_appraisals'] = True
        cfg['pair_id'] += '-recall'
    if args.reply_notifications:
        cfg['reply_notifications'] = True
        cfg['pair_id'] += '-reply-notifications'
    if args.cohort:
        cfg['cohort']=args.cohort
        cfg['pair_id']+=f'-{args.cohort}'
    if args.academic_year is not None:
        cfg['academic_year']=args.academic_year
        cfg['pair_id']+=f'-year{args.academic_year}'
    if args.require_deadline_choice:
        cfg['require_deadline_choice'] = True
        cfg['pair_id'] += '-required-deadline'
    if args.appraisal_v2:
        if not args.require_deadline_choice:parser.error('v2 requires the mandatory deadline condition')
        cfg['appraisal_protocol']='v2'
        cfg['appraisal_validation_revision']=4
        cfg['source_first_appraisal']=True
        cfg['pair_id']+='-appraisal-v2'
        cfg['appraisal_code_commit']=os.getenv('FMP_CODE_COMMIT')
        from .appraisal_v2 import MAX_TOKENS,MAX_CLAIMS,STEP
        cfg.update(appraisal_max_tokens=MAX_TOKENS,appraisal_max_claims=MAX_CLAIMS,small_update_step=STEP)
        if args.stage!='pilot' and not cfg['appraisal_code_commit']:parser.error('v2 requires a code commit')
        cfg['prompt_hash']=hashlib.sha256(b''.join(Path(__file__).with_name(name).read_bytes() for name in ('model.py','appraisal_v2.py'))).hexdigest()
        if args.stage=='pilot' and not args.evidence_gate:
            if args.seed not in (7,11):parser.error('native smoke seeds are 7 and 11')
            if provider!='vllm' or not os.getenv('SLURM_JOB_ID'):parser.error('native smoke requires allocated vLLM')
            cfg.update(count=5,days=5,smoke_observation_days=[2,3,4,5],smoke_response_target=100)
    cfg['scheduled_private_review']=not args.no_private_review
    if args.no_private_review and not (args.baseline and args.stage in ('network','pilot')):
        parser.error('use --no-private-review with a matched natural baseline')
    cfg['group_reply_choice']=True
    cfg['time_window']=REGISTRY['window']
    cfg['future_work']=REGISTRY['future_work']
    cfg['contact_rate_multiplier']=REGISTRY['contact_rate_multiplier']
    cfg['hardware_job_id']=os.getenv('SLURM_JOB_ID')
    if not cfg.get('smoke_observation_days') and args.seed!=REGISTRY['seed']:parser.error('one frozen network seed')
    expected_model='qwen3:8b' if provider=='ollama' else REGISTRY['model']
    expected_revision=REGISTRY['local_revision' if provider=='ollama' else 'revision']
    if cfg['revision']!=expected_revision or cfg['model']!=expected_model:parser.error('model or revision differs from registry')
    if not cfg['revision']:
        parser.error('a frozen model revision is required')
    if args.stage!='pilot' and cfg['model']!='Qwen3-14B-AWQ':
        parser.error('formal runs require the revision-pinned Qwen3-14B-AWQ')
    if args.temperature or args.sampling_seed is not None or args.top_p!=1:
        cfg.update(params)
        cfg['pair_id']+=f'-t{args.temperature:g}-p{args.top_p:g}-s{args.sampling_seed}'
    frozen=None
    if args.stage=='isolation':
        if not args.baseline:parser.error('matched baseline required')
        base=load(args.baseline);b=base['config']
        if b['stage']!='network' or base['status']!='complete' or any(b[k]!=cfg[k] for k in ('count','seed','model','revision','days','budget','code_hash','pair_id')):
            parser.error('incompatible opening')
        if b.get('personal_calendar')!=cfg['personal_calendar']:parser.error('different personal calendar settings')
        if b.get('submission_open_minute')!=cfg.get('submission_open_minute'):parser.error('different submission windows')
        if b.get('comparison_format')!=cfg.get('comparison_format'):parser.error('different comparison formats')
        if args.appraisal_v2 and b.get('appraisal_code_commit')!=cfg['appraisal_code_commit']:parser.error('different v2 code commit')
        from .report import audit_run
        if not audit_run(base)['validation']['passed'] or not mechanism(base)['passed']:
            parser.error('natural baseline failed evidence or mechanism validation')
        frozen={s['actor']:s['state'] for s in base['snapshots'] if
                (s['event']==1 if b.get('repeat_of') or b.get('ablation_of') else s['state'].get('private_opening',{}).get('event')==s['event'])}
        if base['t0_snapshot_hash']!=digest(frozen):
            parser.error('natural baseline opening checksum mismatch')
        cfg['opening_hash']=digest(frozen)
    elif args.baseline:
        from .ablation import matched_opening
        from .report import audit_run
        base=load(args.baseline)
        if not audit_run(base)['validation']['passed'] or not mechanism(base)['passed']:
            parser.error('baseline did not pass the evidence and mechanism checks')
        frozen=matched_opening(base,cfg)
    folder.mkdir(parents=True,exist_ok=True)
    path=folder/'study.sqlite'
    if not args.resume and any(folder.iterdir()):parser.error('new run requires an empty output directory')
    if args.resume and not path.is_file():parser.error('checkpoint missing')
    if not args.resume:
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            new=Path(tmp)/'study.sqlite'
            setup=Study(new,cfg)
            try:setup.initialize(frozen)
            finally:setup.db.close()
            os.link(new,path)
    if args.resume:
        import sqlite3
        with sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True) as check:
            tables={r[0] for r in check.execute("select name from sqlite_master where type='table'")}
            if not {'run','queue','snapshots','calls'}<=tables:
                parser.error('not a study checkpoint')
    # Scheduling and inference state must match on resume. Slurm may allocate a new port and job.
    transport_cfg=cfg.copy()
    if args.resume:
        with sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True) as check:
            saved=json.loads(check.execute('select config from run').fetchone()[0])
        for ephemeral in ('endpoint','hardware_job_id'):
            cfg[ephemeral]=saved[ephemeral]
    run_lock=(folder/'.writer.lock').open('a')
    try:fcntl.flock(run_lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:parser.error('run already has an active writer')
    if args.resume and (folder/'run.json').exists():
        existing=load(args.run_id)
        if existing['config']!=cfg:parser.error('completed package does not match this configuration')
        print(folder,existing['status']);return
    study=Study(path,cfg)
    start=time.monotonic()
    model=Transport(transport_cfg)
    try:data=study.execute(model,workers)
    finally:study.db.close()
    from .report import audit_run, publish
    data['analysis']=audit_run(data)
    if args.stage!='isolation':
        data['mechanism']=mechanism(data)
        if data['status']=='complete' and not data['mechanism']['passed'] and not (args.appraisal_v2 and args.stage=='pilot'):
            data['status']='BLOCKED_MECHANISM'
    openings={s['actor']:s['state'] for s in data['snapshots'] if
        (s['event']==1 if frozen is not None else s['state'].get('private_opening',{}).get('event')==s['event'])}
    data['t0_snapshot_hash']=digest(openings)
    commit=os.getenv('FMP_CODE_COMMIT')
    if not commit:
        rev=subprocess.run(['git','rev-parse','HEAD'],capture_output=True,text=True)
        commit=rev.stdout.strip() or None
    write(folder/'manifest.json',dict(cfg,code_commit=commit,python=sys.version.split()[0],
         gpu=os.getenv('FMP_GPU'),backend_version=os.getenv('FMP_BACKEND_VERSION'),
         final_job_id=transport_cfg['hardware_job_id'],config_hash=digest(cfg),t0_snapshot_hash=data['t0_snapshot_hash'],
         scenario_hash=digest(data['courses']),generation_parameters=REGISTRY['sampling'] | params,status=data['status']))
    data['wall_seconds_this_invocation']=time.monotonic()-start
    data['payload_sha256']=digest(data)
    write(folder/'run.json',data)
    if args.appraisal_v2:
        from .appraisal_analysis import analysis
        write(folder/'appraisal-v2-analysis.json',analysis(data))
    publish(data,folder)
    print(folder,data['status'],len(data['calls']),data['analysis']['validation'],flush=True)
    if data['status'] not in ('complete','smoke_sampled') or not data['analysis']['validation']['passed']:
        raise SystemExit('Run evidence saved; acceptance failed.')

if __name__=='__main__':main()
