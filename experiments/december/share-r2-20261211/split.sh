#!/bin/bash
#SBATCH --account=bozhao_fmp
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=6
#SBATCH --mem=48G
set -euo pipefail
stage=$1
v=$2
year=$3
export FMP_STUDY_CHECKOUT="$PWD" PYTHONPATH="$PWD"
app=/gpfs/work/int/zhiruifan20/fmp-llm/envs/fmp-app-py312/bin/python
out=artifacts/fmp-peer-choice-3
base="$out"
sha256sum --quiet -c SOURCE.sha256
if [[ $stage == T* ]]; then
    export FMP_CODE_COMMIT="temp-$(sha256sum SOURCE.sha256 | cut -c1-16)"
    seed=${SLURM_ARRAY_TASK_ID:?}
    if [[ $stage == T2 ]]; then year=$("$app" temperature_report.py choose); fi
else
    export FMP_CODE_COMMIT="joint-e-$(sha256sum SOURCE.sha256 | cut -c1-16)"
fi
rid="v${v}e-y$year-s42"
flags=(--academic-year "$year" --cohort "year$year" --require-deadline-choice --appraisal-v2 --profile-version "$v" --deliberation-window --reply-notifications --evidence-gate --peer-experience relayed --submission-evidence --share-opportunity --balanced-experience)
run() {
    bash scripts/peer-choice-3.slurm "$@" > "$2-$SLURM_JOB_ID.log" 2>&1
}
case "$stage" in
 pilot) bash run-conditions.sh pilot "$v" ;;
 N) run network "$rid" "${flags[@]}" --recall-appraisals ;;
 P) run isolation "$rid-independent" --baseline "$rid" "${flags[@]}" --recall-appraisals
    run peer-advice "$rid-advice-limit12" "$out/$rid/study.sqlite" --reply-slots 12
    "$app" verify_advice.py "$out/$rid-advice-limit12" ;;
 A1) run network "$rid-noreview" --baseline "$rid" "${flags[@]}" --recall-appraisals --no-private-review ;;
 A2) run network "$rid-norecall" --baseline "$rid" "${flags[@]}" ;;
 T1) id="$rid-advice-limit12-t0-7-s$seed"
     run peer-advice "$id" "$base/$rid/study.sqlite" --reply-slots 12 --temperature 0.7 --top-p 0.8 --sampling-seed "$seed"
     "$app" verify_advice.py "$out/$id" ;;
 T2) id="$rid-t0-7-s$seed"
     flags+=(--recall-appraisals --temperature 0.7 --top-p 0.8 --sampling-seed "$seed")
     run network "$id" --baseline "$rid" "${flags[@]}"
     run isolation "$id-independent" --baseline "$id" "${flags[@]}" ;;
 *) exit 2 ;;
esac
