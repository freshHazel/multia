"""Check the archived baseline and the actual model-visible private-opening requests."""
import json
import sys
from pathlib import Path
from backend.peer_choice.materials import cohort
from backend.peer_choice.model import prepare as request
from isolation import prepare

root, old, tree, version = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], int(sys.argv[4])
release = Path.cwd()
if release.parent.name == 'original':
    for f in sorted((old/tree/'artifacts/fmp-peer-choice-3').glob('*/run.json')):
        cfg, opening = prepare(f.parent, release)
        print(cfg['run_id'], len(opening), cfg['opening_hash'])
cards, states = cohort(30,42,profile_version=version,academic_year=3)
views = {}
reference = 'v2-direct' if tree == 'graph' else 'v'+str(version)
cfg = json.loads((old/tree/'artifacts/fmp-peer-choice-3'/f'{reference}-y3-s42/manifest.json').read_text())
for actor,state in states.items():
    ev=dict(id=1, t=540, actor=actor, kind='private_opening', payload={})
    req=request(cards,state,ev,cfg)
    view=json.loads(req['messages'][1]['content'])
    assert view['profile']['grade_priority']==state['weights']['grade']
    views[actor]=view
file=root/f'preflight-{tree}-{version}.json'
if release.parent.name=='original':
    file.write_text(json.dumps(views))
else:
    orig=json.loads(file.read_text())
    for actor,view in views.items():
        grade=orig[actor]['profile']['grade_priority']
        assert grade < view['profile']['grade_priority'] == round((1+grade)/2,3)
        view['profile']['grade_priority']=grade
        assert view==orig[actor],actor
    print(tree,version,'30 matched opening requests; only grade_priority changes')
