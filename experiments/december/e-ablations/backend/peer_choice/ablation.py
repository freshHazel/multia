"""Load one full network's post-opening private states for a single-factor ablation."""
from .engine import digest

def matched_opening(base, cfg):
    ref=base['config']
    if base['status']!='complete' or ref['stage']!=cfg['stage'] or ref.get('ablation_of'):
        raise ValueError('A completed full run at the same stage is required')
    if not ref.get('recall_appraisals') or not ref.get('scheduled_private_review'):
        raise ValueError('Baseline must have both mechanisms')
    changes=[k for k in ('recall_appraisals','scheduled_private_review') if not cfg.get(k)]
    if len(changes)!=1:
        raise ValueError('Disable exactly one mechanism')
    # Check every non-ephemeral protocol setting, including cohort, seed and model.
    excluded={'run_id','pair_id','code_hash','prompt_hash','appraisal_code_commit','hardware_job_id',
              'endpoint','workers',*changes}
    different=[k for k in ref.keys()|cfg.keys() if k not in excluded and cfg.get(k)!=ref.get(k)]
    if different:
        raise ValueError(f'Incompatible baseline settings: {different}')
    frozen={s['actor']:s['state'] for s in base['snapshots']
            if s['state'].get('private_opening',{}).get('event')==s['event']}
    if len(frozen)!=cfg['count'] or digest(frozen)!=base['t0_snapshot_hash']:
        raise ValueError('Baseline opening population or checksum differs')
    mode='noreview' if changes==['scheduled_private_review'] else 'norecall'
    cfg.update(ablation_of=ref['run_id'],ablation_mode=mode,opening_hash=digest(frozen),
               baseline_code_hash=ref['code_hash'],baseline_payload_sha256=base['payload_sha256'])
    cfg['pair_id']+='-ablation-'+mode
    return frozen
