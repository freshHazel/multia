#!/bin/bash
set -euo pipefail
year=${1:?academic year}
failed=0
cd "${FMP_STUDY_CHECKOUT:?reply capacity release}"
for version in v2-direct v2-clarify v3 v4; do
    rid="$version-y$year-s42"
    tree=main
    if [[ $version == v2-* ]]; then tree=graph; fi
    archive="$FMP_YEAR_ROOT/$tree/artifacts/fmp-peer-choice-3/$rid/study.sqlite"
    output="$rid-advice-limit12"
    if bash scripts/peer-choice-3.slurm peer-advice "$output" "$archive" --reply-slots 12 > "artifacts/$output-$SLURM_JOB_ID.log" 2>&1 &&
       PYTHONPATH=. /gpfs/work/int/zhiruifan20/fmp-llm/envs/fmp-app-py312/bin/python verify_advice.py "artifacts/fmp-peer-choice-3/$output"; then
        echo "$output verified"
    else
        echo "$output failed"; failed=1
    fi
done
exit "$failed"
