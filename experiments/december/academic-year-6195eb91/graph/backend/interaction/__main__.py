import hashlib
import argparse
import json
import os
from pathlib import Path
from .inference import infer
from .analysis import audit
from .runtime import Run, encode
from .design import VERSION
from .natural import VERSION as NATURAL
from .interface import VERSION as NEW
from .peer import VERSION as PEER

PROMPT="""Roleplay the synthetic student. Return one JSON object. Choose ONE action based on your own goals,
visible evidence and trigger. Use English. wait is valid. When waiting for an announced handbook release, you can opt in to that one notification with notify=handbook_release. Otherwise wait silently. Include action, reason and concern.
send requires text, course (course id string), channel (direct, multicast or group), recipients (contact IDs),
speech (question, statement or reply), optional source (read evidence id), reply_to (read question id), intent (considering or decided only for your own
explicitly expressed intention). Do not invent course facts. read requires message (numeric unread inbox id).
consult requires course and released handbook. judge requires source, exact quote, course, dimension
(interest,career,teaching,workload,grade,assessment,team or peer) and value 0..1 (higher workload is more
demanding; peer indicates your willingness to study together). commit requires eligible course.
plan requires positive delay in minutes. Reconsider independently when that time comes. No communication quota. Distinguish synthetic priors (unknown=true) from observed course facts. When explaining alignment, check the actual course topic, personal interest and career goal separately. Keep explanations under 40 words."""
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('stage',choices=['pilot','network','isolation','sensitivity','exposure','replay'])
    parser.add_argument('database',type=Path)
    parser.add_argument('--resume',action='store_true')
    parser.add_argument('--budget',type=int,default=8)
    parser.add_argument('--seed',type=int,default=42)
    parser.add_argument('--days',type=int,default=14)
    parser.add_argument('--baseline',type=Path,help='Verified natural run containing the frozen private opening')
    parser.add_argument('--count',type=int,help='Pilot 2–6, network 20–30')
    parser.add_argument('--reminder-days',type=int,nargs='*',default=[3,1])
    parser.add_argument('--contact-intensity',choices=['low','baseline','high'])
    parser.add_argument('--exposure-arm',choices=['no_exposure','choice_only','choice_plus_reason','neutral_message'])
    parser.add_argument('--max-utterances',type=int,default=6)
    parser.add_argument('--required-choice', action='store_true', help='Revision 4: course-grounded decisions and mandatory deadline submission')
    parser.add_argument('--practical-cohort',action='store_true',help='R5 broad preferences, 70-person networks, mandatory choice')
    args=parser.parse_args()
    if args.max_utterances<1:parser.error('max-utterances must be positive')
    path=args.database
    fork=args.stage in ('isolation','sensitivity','exposure')
    if fork!=bool(args.baseline):parser.error('only experimental branches require --baseline')
    if (args.stage=='exposure')!=bool(args.exposure_arm):parser.error('exposure requires --exposure-arm')
    if (args.stage=='sensitivity')!=bool(args.contact_intensity):parser.error('sensitivity requires --contact-intensity')
    if args.count is not None and not (args.stage=='pilot' and 2<=args.count<=6 or args.stage=='network' and (args.count==70 if args.practical_cohort else 20<=args.count<=30)):
        parser.error('choose 2–6 for a pilot or 20–30 for a network')
    if args.days<2 or args.budget<1 or any(n<1 for n in args.reminder_days):parser.error('invalid calendar or budget')
    if args.stage=='replay' or args.resume:
        if not path.is_file():parser.error('database missing')
    elif path.exists() or path.with_suffix('.json').exists():
        parser.error('run ID already exists')
    if path.suffix!='.sqlite':parser.error('database must end in .sqlite')
    if args.stage=='replay':
        run=Run(path)
    else:
        from . import design, population
        from .verify import verify
        files=sorted(Path(__file__).parent.glob('*.py'))+[Path(population.__file__).parents[1]/f for f in ('domain.py','decision.py')]
        cfg=dict(protocol=PEER,max_utterances=args.max_utterances,task_contract_revision=5 if args.practical_cohort else 4 if args.required_choice else 3,run_id=path.stem,stage=args.stage,seed=args.seed,days=args.days,budget=args.budget,
                 count=args.count or (70 if args.practical_cohort and args.stage=="network" else 24 if args.stage=='network' else 6),model=os.getenv('FMP_MODEL','qwen3:8b'),
                 revision=os.getenv('FMP_MODEL_REVISION',''),survey_complete=74,strict_rankings=70,
                 contact_intensity=args.contact_intensity or 'baseline',
                 reminders=sorted({(args.days-n)*1440 for n in args.reminder_days if n<args.days}),
                 documents={str(i):dict(text=t,available=0,source='official synthetic handbook') for i,t in enumerate(design.HANDBOOK,1)},
                 code_hash=hashlib.sha256(b''.join(p.read_bytes() for p in files)).hexdigest())
        frozen=None
        if fork:
            verify(args.baseline)
            base=json.loads(args.baseline.read_text())
            prior=base['config']
            if prior['protocol']!=PEER or prior['stage'] not in ('pilot','network'):parser.error('incompatible baseline')
            for key in ('seed','budget','days','model','revision','code_hash','documents','reminders','max_utterances'):
                if cfg[key]!=prior[key]:parser.error('baseline mismatch: '+key)
            if prior.get('task_contract_revision') != cfg['task_contract_revision']:parser.error('baseline decision contract mismatch')
            frozen={s['actor']:s['state'] for s in base['snapshots'] if s['t']==0}
            cfg.update(count=prior['count'],baseline=prior['run_id'],baseline_sha256=base['payload_sha256'])
        if os.getenv('SLURM_JOB_ID'):
            cfg['compute']={k:os.getenv(k) for k in ('SLURM_JOB_ID','SLURM_JOB_PARTITION','FMP_GPU','FMP_VLLM_VERSION')}
        if args.exposure_arm:cfg['exposure_arm']=args.exposure_arm
        cfg['run_kind']='formal' if cfg['count']>=20 else 'pilot'
        if cfg['run_kind']=='formal' and not (os.getenv('SLURM_JOB_ID') and cfg['model']=='Qwen3-14B-AWQ' and cfg['revision']):
            parser.error('formal networks require Slurm and a revision-pinned Qwen3-14B-AWQ')
        if not args.resume:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.touch(exist_ok=False)
        run=Run(path)
        if args.resume:
            saved=json.loads(run.db.execute('select config from run').fetchone()[0])
            if {k:v for k,v in saved.items() if k!='compute'}!={k:v for k,v in cfg.items() if k!='compute'}:
                parser.error('resume config mismatch')
        else:
            run.initialize(cfg,frozen=frozen)
        while run.step(lambda ctx: infer(ctx,PROMPT,cfg)):pass
    run.db.execute('BEGIN')
    try:data=run.export()
    finally:run.db.rollback()
    if data['config']['protocol'] not in (VERSION,NATURAL,NEW,PEER,'fmp-peer-choice-1'):parser.error('wrong protocol')
    if data['config']['protocol']==PEER:
        frozen={s['actor']:s['state'] for s in data['snapshots'] if s['t']==0}
        if all('private_opening' in s for s in frozen.values()):
            data['t0_snapshot_sha256']=hashlib.sha256(encode(frozen).encode()).hexdigest()
    data['analysis']=audit(data)
    data['payload_sha256']=hashlib.sha256(encode(data).encode()).hexdigest()
    target=path.with_suffix('.json')
    import tempfile
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=target.parent,delete=False) as f:
        f.write(encode(data))
    Path(f.name).replace(target)
    if data['status']=='invalid_due_to_observer_leak':raise SystemExit('Observer leak detected in request preflight.')
    if data['status']=='submission_incomplete':raise SystemExit('Missing validated deadline submission; excluded from completed runs.')
    if data['status']=='opening_failed':raise SystemExit('Private baseline incomplete; see recorded failures.')
    print(data['status'],len(data['events']),'events',len(data['calls']),'calls')

if __name__=='__main__':main()
