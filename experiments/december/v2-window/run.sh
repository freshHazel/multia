#!/bin/bash
set -euo pipefail
release=$PWD
variant=$1
year=$2
cd "$release/$variant"
export FMP_STUDY_CHECKOUT="$PWD"
export PAIR_TOOLS="$release/tools"
export FMP_CODE_COMMIT="v2-window-$(cat "$release/RELEASE")"
export FMP_APP_PYTHON=/gpfs/work/int/zhiruifan20/fmp/course-choice-30/advice-v2-9a940204/graph/venv/bin/python
root=artifacts/fmp-peer-choice-3
for v in v2-direct v2 v2-clarify; do
    rid="$v-$variant-y$year-window-s42"
    args=(--academic-year "$year" --require-deadline-choice --appraisal-v2 --deliberation-window)
    if [[ $v != v2 ]]; then args+=(--advice-mode "${v#v2-}"); fi
    if [[ $v != v2-direct ]]; then
        args+=(--opening-file "$root/v2-direct-$variant-y$year-window-s42/year-opening.json")
    fi
    bash scripts/peer-choice-3.slurm network "$rid" "${args[@]}"
    PAIR_SOURCE="$PWD/$root/$rid" bash scripts/peer-choice-3.slurm isolation "$rid-independent"
    PYTHONPATH="$PWD" "$FMP_APP_PYTHON" "$PAIR_TOOLS/check.py" "$rid"
    if [[ $variant == gpa && $v != v2 ]]; then
        ( export FMP_STUDY_CHECKOUT="$release/replies"; cd "$FMP_STUDY_CHECKOUT"
          bash scripts/peer-choice-3.slurm peer-advice "$rid-advice-limit12" "$release/$variant/$root/$rid/study.sqlite" --reply-slots 12
          PYTHONPATH="$PWD" "$FMP_APP_PYTHON" verify_advice.py "$root/$rid-advice-limit12" )
    fi
done
