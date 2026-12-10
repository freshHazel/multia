"""Construct separate, replayable releases. Never edit historical runs in place."""
import shutil
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
source = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else here.parent / 'academic-year-6195eb91'
target = Path(sys.argv[1]).resolve()
for variant in ('original', 'gpa'):
    for tree in ('graph','main'):
        out = target / variant / tree
        out.mkdir(parents=True)
        for item in ('backend', 'scripts'):
            shutil.copytree(source/tree/item, out/item, ignore=shutil.ignore_patterns('__pycache__'))
        materials = out/'backend/peer_choice/materials.py'
        if variant == 'gpa':
            text = materials.read_text()
            anchor = '    freeze_profiles(states, seed)'
            assert text.count(anchor) == 1
            materials.write_text(text.replace(anchor, """    if academic_year == 3:
        for state in states.values():
            # Synthetic GPA emphasis: close half the remaining distance to 1.
            priority = round((1 + state['profile']['grade_priority']) / 2, 3)
            state['weights']['grade'] = priority
            state['profile']['grade_priority'] = priority
""" + anchor))
        slurm = out/'scripts/peer-choice-3.slurm'
        cmd = '"$app" -m backend.peer_choice "$stage" "$rid" --workers 2 "$@"'
        text = slurm.read_text()
        assert text.count(cmd)==1
        text = text.replace(cmd, '''if [[ "$stage" == isolation && -n "${PAIR_SOURCE:-}" ]]; then
    PYTHONPATH="$PWD" "$app" "$PAIR_TOOLS/isolation.py" "$PAIR_SOURCE" "artifacts/fmp-peer-choice-3/$rid"
else
    '''+cmd+'''
fi''')
        slurm.write_text(text)
