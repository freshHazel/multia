#!/bin/bash
#SBATCH --account=bozhao_fmp
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=6
#SBATCH --mem=48G
#SBATCH --time=18:00:00
set -euo pipefail
export FMP_STUDY_CHECKOUT="$PWD"
export FMP_CODE_COMMIT="v4e-$(sha256sum SOURCE.sha256 | cut -c1-16)"
sha256sum --quiet -c SOURCE.sha256
year=${SLURM_ARRAY_TASK_ID:-2}
flags=(--academic-year "$year" --cohort "year$year" --require-deadline-choice --appraisal-v2 --profile-version 4 --deliberation-window --recall-appraisals --reply-notifications --evidence-gate --peer-experience relayed --submission-evidence)
if [[ $1 == pilot ]]; then
  bash scripts/peer-choice-3.slurm pilot v4e-pilot-y2-s42 "${flags[@]}"
  exit
fi
rid="v4e-y$year-s42"
out=artifacts/fmp-peer-choice-3
bash scripts/peer-choice-3.slurm network "$rid" "${flags[@]}"
bash scripts/peer-choice-3.slurm isolation "$rid-independent" --baseline "$rid" "${flags[@]}"
bash scripts/peer-choice-3.slurm peer-advice "$rid-advice-limit12" "$out/$rid/study.sqlite" --reply-slots 12
"${FMP_STACK_DIR:-/gpfs/work/int/zhiruifan20/fmp-llm}/envs/fmp-app-py312/bin/python" verify_advice.py "$out/$rid-advice-limit12"
