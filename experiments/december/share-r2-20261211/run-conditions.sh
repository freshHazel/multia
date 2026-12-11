#!/bin/bash
#SBATCH --account=bozhao_fmp
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=6
#SBATCH --mem=48G
#SBATCH --time=24:00:00
set -euo pipefail
phase=$1
version=$2
year=${SLURM_ARRAY_TASK_ID:-2}
export FMP_STUDY_CHECKOUT="$PWD"
export FMP_CODE_COMMIT="joint-e-$(sha256sum SOURCE.sha256 | cut -c1-16)"
sha256sum --quiet -c SOURCE.sha256
flags=(--academic-year "$year" --cohort "year$year" --require-deadline-choice --appraisal-v2 --profile-version "$version" --deliberation-window --reply-notifications --evidence-gate --peer-experience relayed --submission-evidence --share-opportunity --balanced-experience)
app=/gpfs/work/int/zhiruifan20/fmp-llm/envs/fmp-app-py312/bin/python
out=artifacts/fmp-peer-choice-3
stage=network
rid="v${version}e-y$year-s42"
if [[ $phase == pilot ]]; then
    stage=pilot
    rid="v${version}e-pilot-y$year-s42"
fi
run() {
    local name=$2
    bash scripts/peer-choice-3.slurm "$@" > "$name-$SLURM_JOB_ID.log" 2>&1
}
run "$stage" "$rid" "${flags[@]}" --recall-appraisals
if [[ $phase == formal ]]; then
    run isolation "$rid-independent" --baseline "$rid" "${flags[@]}" --recall-appraisals
    run peer-advice "$rid-advice-limit12" "$out/$rid/study.sqlite" --reply-slots 12
    "$app" verify_advice.py "$out/$rid-advice-limit12"
fi
run "$stage" "$rid-noreview" --baseline "$rid" "${flags[@]}" --recall-appraisals --no-private-review
run "$stage" "$rid-norecall" --baseline "$rid" "${flags[@]}"
