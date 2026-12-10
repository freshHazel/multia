#!/bin/bash
set -euo pipefail
version=$1
scenario=$2
year=$3
tree=graph
if [[ $version == v3 || $version == v4 ]]; then tree=main; fi
export PAIR_TOOLS="$PWD/tools"
variant=original
if [[ $scenario == gpa ]]; then variant=gpa; fi
export FMP_STUDY_CHECKOUT="$PWD/$variant/$tree"
export FMP_APP_PYTHON=/gpfs/work/int/zhiruifan20/fmp/course-choice-30/advice-v2-9a940204/graph/venv/bin/python
export FMP_CODE_COMMIT="year-pairs-$variant-$(cat RELEASE)"
release=$PWD
old="$PWD/../academic-year-6195eb91"
cd "$FMP_STUDY_CHECKOUT"
root=artifacts/fmp-peer-choice-3
rid="$version-y$year-s42"
args=(--require-deadline-choice --appraisal-v2)
if [[ $year != mixed ]]; then args+=(--academic-year "$year"); fi
case "$version" in
    v2-direct|v2-clarify)
        args+=(--advice-mode "${version#v2-}")
        if [[ $year == mixed ]]; then
            args+=(--opening-file "$release/../advice-v2-9a940204/graph/research/advice-graph/sat-opening.json")
        elif [[ $version == v2-clarify ]]; then
            args+=(--opening-file "$root/v2-direct-y$year-s42/year-opening.json")
        fi;;
    v3|v4) args+=(--profile-version "${version#v}" --deliberation-window --recall-appraisals --reply-notifications);;
    v2) ;;
    *) exit 2;;
esac
if [[ $scenario == archived ]]; then
    baseline="$old/$tree/$root/$rid"
else
    bash scripts/peer-choice-3.slurm network "$rid" "${args[@]}"
    baseline="$PWD/$root/$rid"
fi
PAIR_SOURCE="$baseline" bash scripts/peer-choice-3.slurm isolation "$rid-independent"
# Repeat the published 12-slot comparison for the four versions in the old table.
if [[ $scenario == gpa && $version != v2 ]]; then
    export FMP_STUDY_CHECKOUT="$release/replies"
    cd "$FMP_STUDY_CHECKOUT"
    output="$rid-gpa-advice-limit12"
    bash scripts/peer-choice-3.slurm peer-advice "$output" "$baseline/study.sqlite" --reply-slots 12
    PYTHONPATH="$PWD" "$FMP_APP_PYTHON" verify_advice.py "$root/$output"
fi
