#!/bin/bash
#SBATCH --account=bozhao_fmp
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=6
#SBATCH --mem=48G
#SBATCH --time=24:00:00
set -euo pipefail
export FMP_STUDY_CHECKOUT="$PWD" PYTHONPATH="$PWD"
export FMP_CODE_COMMIT="temp-$(sha256sum SOURCE.sha256 | cut -c1-16)"
sha256sum --quiet -c SOURCE.sha256
app=/gpfs/work/int/zhiruifan20/fmp-llm/envs/fmp-app-py312/bin/python
out=artifacts/fmp-peer-choice-3
main="../share-r4-cc6a365/$out"
# Keep the parent runs in their original release; link only the specific output files read by the reports.
reference() {
  local id=$1
  shift
  mkdir -p "$out/$id"
  for file in "$@"; do
    test -f "$main/$id/$file"
    if [[ ! "$main/$id/$file" -ef "$out/$id/$file" ]]; then
      ln -f "$main/$id/$file" "$out/$id/$file"
    fi
  done
}
if [[ $1 == advice ]]; then
  year=$2
  rid="v4e-y$year-s42"
  reference "$rid" run.json v4e-quality.json
  reference "$rid-advice-limit12" study.sqlite submissions.csv summary.json
  "$app" scripts/verify-peer-choice-3.py "$rid"
  "$app" temperature_report.py check "$year"
  for seed in 1 2 3 4 5; do
    id="$rid-advice-limit12-t0-7-s$seed"
    bash scripts/peer-choice-3.slurm peer-advice "$id" "$main/$rid/study.sqlite" --reply-slots 12 --temperature 0.7 --top-p 0.8 --sampling-seed "$seed"
    "$app" verify_advice.py "$out/$id"
  done
  "$app" temperature_report.py advice "$year"
else
  year=$("$app" temperature_report.py choose)
  rid="v4e-y$year-s42"
  reference "$rid-independent" run.json v4e-quality.json
  for seed in 1 2 3; do
    id="$rid-t0-7-s$seed"
    flags=(--academic-year "$year" --cohort "year$year" --require-deadline-choice --appraisal-v2 --profile-version 4 --deliberation-window --reply-notifications --recall-appraisals --evidence-gate --peer-experience relayed --submission-evidence --share-opportunity --balanced-experience --temperature 0.7 --top-p 0.8 --sampling-seed "$seed")
    bash scripts/peer-choice-3.slurm network "$id" --baseline "$rid" "${flags[@]}"
    bash scripts/peer-choice-3.slurm isolation "$id-independent" --baseline "$id" "${flags[@]}"
  done
  "$app" temperature_report.py compare "$year"
fi
