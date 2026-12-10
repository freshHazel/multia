"""Check the formal manifest, direct launch instruction, and measured release criteria."""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.peer_choice.__main__ import load
from backend.peer_choice.native_smoke import assess, RELEASE_CRITERIA
from backend.peer_choice.frozen_opening import OPENING_SHA256, SOURCE_RUN, opening_package


if __name__ == '__main__':
    manifest = json.loads(Path('smoke-v2/formal-manifest.json').read_text())
    sample = load(manifest['smoke_run'])
    measured = assess(sample)
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    expected = dict(code_commit=head, seed=42, opening_sha256=OPENING_SHA256, partition='gpu3090',
                    appraisal_max_tokens=4096, max_claims=3, small_update_step=.05,
                    criteria=RELEASE_CRITERIA, smoke_commit=sample['config']['appraisal_code_commit'],
                    smoke_payload_sha256=sample['payload_sha256'], authorization='direct_submission')
    if not measured['passed'] or any(manifest.get(k) != v for k, v in expected.items()):
        raise SystemExit('Formal manifest, authorization or measured smoke criteria mismatch.')
    path = Path('artifacts/v2-frozen-opening.json')
    path.write_text(json.dumps(opening_package(load(SOURCE_RUN)), ensure_ascii=False))
