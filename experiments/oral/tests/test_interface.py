import json
from backend.interaction import interface
from backend.interaction.runtime import Run
from backend.interaction.inference import action_schema

def test_notice_wait_and_reported_rank(tmp_path):
    r=Run(tmp_path/'new.sqlite')
    r.initialize(dict(protocol=interface.VERSION,count=6,seed=42,stage='pilot',budget=3,days=5,reminders=[5760]))
    def model(ctx):
        available=ctx['handbooks_available']
        assert available==('official_notice' in ctx)
        assert all(not k.startswith('handbook-') for k in ctx['state']['seen'])
        branches=action_schema(ctx)['oneOf'];order=[b['properties']['action']['enum'][0] for b in branches]
        assert ('consult' in order)==(available and ctx['trigger']!='deadline_final')
        assert order==sorted(order,key=ctx['option_order'].index)
        ranks=[r['course'] for r in ctx['ranking']]
        result=dict(action='none',reason='No further action.')
        if ctx['initial_act']:result=dict(action='wait',wait_hours=1,reason='Revisit after class.',concern='',
            explained_course=ranks[1],reported_rank_order=ranks[::-1],largest_score_term='peer',initial_reason='My preference.')
        if ctx['trigger']=='deadline_final':result=dict(action='reserve',reason='Still considering.')
        return result,{},0
    while r.step(model):pass
    d=r.export();end={s['actor']:s for s in d['snapshots']}
    assert sum(e['kind']=='official_delivery' for e in d['events'])==6
    assert len({s['state']['official_notice']['read'] for s in end.values()})>1
    assert len({tuple(next(iter(s['state']['option_orders'].values()))) for s in end.values()})>1
    for s in end.values():
        st=s['state'];assert st['official_notice']['read']==1440+st['check_delay']
        initial=st['initial_position'];eid=str(initial['event'])
        assert st['explanations'][eid]['explanation_inconsistency']
        assert st['explanations'][eid]['python_first']==initial['course']
        wait=st['wait_schedule'][eid];assert wait['requested']==st['check_delay']+60
        assert wait['scheduled']==st['check_delay']+max(60,st['review_interval'])
