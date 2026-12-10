"""Count pre-submission peer appraisal attempts, including retries, for both versions."""
import json
import sys
from collections import Counter
from pathlib import Path
from backend.peer_choice.__main__ import load

def measure(rid):
    run=load(rid)
    cfg=run['config']
    assert cfg['stage']=='network' and cfg['submission_open_minute']==3420
    assert cfg['comparison_format']=='fixed_factors'
    assert not cfg.get('recall_appraisals') and not cfg.get('reply_notifications')
    events={e['id']:e for e in run['events']}
    submitted={events[c['event']]['actor']:c['event'] for c in run['calls'] if c['response'].get('action')=='submit'}
    assert len(submitted)==30 and all(events[i]['t']>=3420 for i in submitted.values())
    passed=attempts=retries=0
    errors=Counter()
    for c in run['calls']:
        result=c['usage'].get('appraisal_v2')
        if not result:continue
        event=events[c['event']]
        ctx=json.loads(c['usage']['request_context']['messages'][1]['content'])
        if ctx['source']['source_type']!='peer statement' or (event['t'],event['id']) >= (events[submitted[event['actor']]]['t'],submitted[event['actor']]):continue
        assert 'comparison_sentences' in ctx
        attempts+=1; passed+=int(result['adopted']); retries+=int(result['attempt']==2)
        errors.update(result['error_codes'])
    report=dict(attempts=attempts,passed=passed,retries=retries,pass_rate=passed/attempts if attempts else None,errors=errors)
    path=Path('artifacts/fmp-peer-choice-3')/rid
    (path/'pre-submission-peer-quality.json').write_text(json.dumps(report,indent=2))
    print(report)
if __name__=='__main__':measure(sys.argv[1])
