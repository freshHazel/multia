#!/bin/bash
#SBATCH --account=bozhao_fmp
#SBATCH --partition=sat3090
#SBATCH --qos=sat4gpus
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=6
#SBATCH --mem=48G
#SBATCH --time=04:00:00
#SBATCH --job-name=v4e-y2-norecall-fix
#SBATCH --output=rerun-%j.log
set -euo pipefail
sha256sum --quiet -c SOURCE.sha256
export FMP_STUDY_CHECKOUT="$PWD" PYTHONPATH="$PWD"
export FMP_CODE_COMMIT="submission-citations-$(sha256sum SOURCE.sha256 | cut -c1-16)"
bash scripts/peer-choice-3.slurm network v4e-y2-s42-norecall-citationfix --baseline v4e-y2-s42 \
  --academic-year 2 --cohort year2 --require-deadline-choice --appraisal-v2 --profile-version 4 \
  --deliberation-window --reply-notifications --evidence-gate --peer-experience relayed \
  --submission-evidence --share-opportunity --balanced-experience
