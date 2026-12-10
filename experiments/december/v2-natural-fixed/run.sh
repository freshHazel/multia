#!/bin/bash
set -euo pipefail
year=$1
export FMP_STUDY_CHECKOUT="$PWD/release"
export FMP_APP_PYTHON="/gpfs/work/int/zhiruifan20/fmp/course-choice-30/advice-v2-9a940204/graph/venv/bin/python"
export FMP_CODE_COMMIT="natural-fixed-$(cat RELEASE)"
cd "$FMP_STUDY_CHECKOUT"
args=(--academic-year "$year" --require-deadline-choice --appraisal-v2 --deliberation-window)
for mode in direct clarify; do
    id="v2-$mode-y$year-window-fixed-s42"
    if [[ $mode == clarify ]]; then args+=(--opening-file "artifacts/fmp-peer-choice-3/v2-direct-y$year-window-fixed-s42/year-opening.json"); fi
    bash scripts/peer-choice-3.slurm network "$id" "${args[@]}" --advice-mode "$mode"
    "$FMP_APP_PYTHON" measure.py "$id"
done
