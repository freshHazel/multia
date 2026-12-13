"""Load one full network's post-opening private states for a single-factor ablation."""
from .engine import digest

def matched_opening(base, cfg):
    ref=base['config']
    if base['status']!='complete' or ref['stage']!=cfg['stage'] or ref.get('ablation_of'):
        raise ValueError('A completed full run at the same stage is required')
    if not ref.get('recall_appraisals') or not ref.get('scheduled_private_review'):
        raise ValueError('Baseline must have both mechanisms')
    changes=[k for k in ('recall_appraisals','scheduled_private_review') if not cfg.get(k)]
    repeat=cfg.get('temperature',0)>0 and not changes
    if repeat and (ref.get('temperature',0)!=0 or ref.get('repeat_of')):
        raise ValueError('Temperature repeats require the full temperature-zero baseline')
    if not repeat and len(changes)!=1:
        raise ValueError('Disable exactly one mechanism')
    # Check every non-ephemeral protocol setting, including cohort, seed and model.
    excluded={'run_id','pair_id','code_hash','prompt_hash','appraisal_code_commit','hardware_job_id',
              'endpoint','workers',*changes}
    if cfg.get('submission_citation_revision')==2 and not ref.get('submission_citation_revision'):
        excluded.add('submission_citation_revision')
    if repeat:
        excluded.update(('temperature','top_p','sampling_seed'))
    different=[k for k in ref.keys()|cfg.keys() if k not in excluded and cfg.get(k)!=ref.get(k)]
    if different:
        raise ValueError(f'Incompatible baseline settings: {different}')
    frozen={s['actor']:s['state'] for s in base['snapshots']
            if s['state'].get('private_opening',{}).get('event')==s['event']}
    if len(frozen)!=cfg['count'] or digest(frozen)!=base['t0_snapshot_hash']:
        raise ValueError('Baseline opening population or checksum differs')
    if repeat:
        cfg.update(repeat_of=ref['run_id'],opening_hash=digest(frozen),baseline_code_hash=ref['code_hash'],
                   baseline_sampling=dict(temperature=ref.get('temperature',0),top_p=ref.get('top_p',1),sampling_seed=ref.get('sampling_seed')),
                   baseline_payload_sha256=base['payload_sha256'])
        return frozen
    mode='noreview' if changes==['scheduled_private_review'] else 'norecall'
    cfg.update(ablation_of=ref['run_id'],ablation_mode=mode,opening_hash=digest(frozen),
               baseline_code_hash=ref['code_hash'],baseline_payload_sha256=base['payload_sha256'])
    cfg['pair_id']+='-ablation-'+mode
    return frozen
