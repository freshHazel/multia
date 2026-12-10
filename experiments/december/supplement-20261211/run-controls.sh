#!/bin/bash
#SBATCH --job-name=fmp-year-controls
#SBATCH --partition=sat3090
#SBATCH --account=bozhao_fmp
#SBATCH --qos=sat4gpus
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=6
#SBATCH --mem=48G
#SBATCH --time=03:00:00
# 补跑 A：为已完成的分年级自然组补独立组（isolation）。
# 运行在原 academic-year-6195eb91 发布目录的 main 树，不改任何代码，
# 这样独立组和自然组的代码哈希、开场快照校验才能通过。
set -euo pipefail
root=${FMP_YEAR_ROOT:-/gpfs/work/int/zhiruifan20/fmp/course-choice-30/academic-year-6195eb91}
export FMP_CODE_COMMIT=source-academic-year-6195eb91
cd "$root/main"
export FMP_STUDY_CHECKOUT="$PWD"
failed=0
for version in ${VERSIONS:-v4 v3}; do
  for year in ${YEARS:-2 3}; do
    base="$version-y$year-s42"
    rid="$base-control"
    if bash scripts/peer-choice-3.slurm isolation "$rid" --baseline "$base" \
        --academic-year "$year" --require-deadline-choice --appraisal-v2 \
        --profile-version "${version#v}" --deliberation-window --recall-appraisals --reply-notifications \
        > "artifacts/$rid-$SLURM_JOB_ID.log" 2>&1; then
      echo "$rid completed"
    else
      echo "$rid failed"; failed=1
    fi
  done
done
exit "$failed"
