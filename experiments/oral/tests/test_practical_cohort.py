import json
import sys
from backend.interaction import __main__ as cli, verify, snapshot_study
from backend.interaction.peer import decision_evidence


def test_seventy_pair_and_recipient_snapshot(tmp_path, monkeypatch):
    monkeypatch.setenv('SLURM_JOB_ID','fixture')
    monkeypatch.setenv('FMP_MODEL','Qwen3-14B-AWQ')
    monkeypatch.setenv('FMP_MODEL_REVISION','test')
    def model(ctx,prompt,cfg):
        if ctx.get('snapshot_judgement'):return dict(order=ctx['eligible'],reason='Fixture.'),{},0
        cid=ctx['eligible'][0]
        if ctx.get('private_opening'):
            return dict(course=cid,alternative=ctx['eligible'][1],tradeoff='Scheduling',reason='Timing',questions=[]),{},0
        if ctx['task']=='commit':
            name=next(c['name'] for c in ctx['courses'] if c['id']==cid)
            return dict(action='commit',course=cid,reason=name+' is feasible.',decision_evidence=decision_evidence(ctx,cid)[0]),{},0
        return dict(action='none',reason='No action.'),{},0
    monkeypatch.setattr(cli,'infer',model)
    monkeypatch.setattr(snapshot_study,'infer',model)
    def run(stage,*args):
        db=tmp_path/(stage+'.sqlite')
        monkeypatch.setattr(sys,'argv',['run',stage,str(db),'--days','2','--practical-cohort',*args])
        cli.main()
        file=db.with_suffix('.json')
        verify.verify(file)
        return json.loads(file.read_text())
    n=run('network','--count','70')
    starts={s['actor']:s['state'] for s in n['snapshots'] if s['t']==0}
    assert len(starts)==70 and sum(s['topic_led'] for s in starts.values())==14
    file=tmp_path/'network.json'
    i=run('isolation','--baseline',str(file))
    assert n['t0_snapshot_sha256']==i['t0_snapshot_sha256']
    snapshot_study.study(file,tmp_path/'arms','exposure')
    assert len(list((tmp_path/'arms').glob('*.json')))==4
