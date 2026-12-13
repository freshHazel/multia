#!/bin/bash
#SBATCH --account=bozhao_fmp
#SBATCH --partition=sat3090
#SBATCH --qos=sat4gpus
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=6
#SBATCH --mem=48G
#SBATCH --time=24:00:00
set -euo pipefail
version=${1:?v4 or v4e}
year=${2:?2 or 3}
case "$version:$year" in v4:2|v4:3|v4e:2|v4e:3) ;; *) exit 2 ;; esac
sha256sum --quiet -c SOURCE.sha256
export FMP_STUDY_CHECKOUT="$PWD" PYTHONPATH="$PWD" FMP_REVIEW_RUN=1
export FMP_CODE_COMMIT="marks71-68-$(sha256sum SOURCE.sha256 | cut -c1-16)"
app=/gpfs/work/int/zhiruifan20/fmp-llm/envs/fmp-app-py312/bin/python
rid="$version-y$year-marks71-68-s42"
out=artifacts/fmp-peer-choice-3
flags=(--academic-year "$year" --cohort "year$year" --require-deadline-choice --appraisal-v2 --profile-version 4 --deliberation-window --reply-notifications)
if [[ $version == v4e ]]; then
  flags+=(--evidence-gate --peer-experience relayed --submission-evidence --share-opportunity --balanced-experience)
fi
run() {
  local label=$2
  bash scripts/peer-choice-3.slurm "$@" > "$label-$SLURM_JOB_ID.log" 2>&1
}
run network "$rid" "${flags[@]}" --recall-appraisals
failed=0
run isolation "$rid-independent" --baseline "$rid" "${flags[@]}" --recall-appraisals || failed=1
if [[ $version == v4 ]]; then
  if run peer-advice "$rid-advice" "$out/$rid/study.sqlite"; then
    "$app" verify_advice.py "$out/$rid-advice" || failed=1
  else failed=1
  fi
fi
if run peer-advice "$rid-advice-limit12" "$out/$rid/study.sqlite" --reply-slots 12; then
  "$app" verify_advice.py "$out/$rid-advice-limit12" || failed=1
else failed=1
fi
run network "$rid-noreview" --baseline "$rid" "${flags[@]}" --recall-appraisals --no-private-review || failed=1
run network "$rid-norecall" --baseline "$rid" "${flags[@]}" || failed=1
"$app" check-results.py "$version" "$year" || failed=1
exit "$failed"
