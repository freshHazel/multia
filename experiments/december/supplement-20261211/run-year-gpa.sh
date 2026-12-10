#!/bin/bash
#SBATCH --job-name=fmp-year-gpa
#SBATCH --partition=sat3090
#SBATCH --account=bozhao_fmp
#SBATCH --qos=sat4gpus
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=6
#SBATCH --mem=48G
#SBATCH --time=24:00:00
# 补跑 B：带问卷 GPA 设定的 v3 / v4，一个年级一个作业：
#   sbatch run-year-gpa.sh 2        # v4 大二（默认）
#   VERSION=3 sbatch run-year-gpa.sh 3   # v3 大三
# 每个年级依次跑：自然组 → 独立组 → 随机 12 人答复，最后逐人核验。
# 不跑 30 人全员答复（30 人都得到回答不符合现实）。
set -euo pipefail
year=${1:?academic year 2 or 3}
cd "${FMP_STUDY_CHECKOUT:?path of the uploaded release folder}"
version=${VERSION:-4}
case "$version" in 3|4) ;; *) echo "VERSION must be 3 or 4"; exit 2;; esac
export FMP_CODE_COMMIT=${FMP_CODE_COMMIT:-supplement-20261211-year-gpa}
app=${FMP_APP_PYTHON:-/gpfs/work/int/zhiruifan20/fmp-llm/envs/fmp-app-py312/bin/python}
flags=(--academic-year "$year" --cohort "year$year" --require-deadline-choice --appraisal-v2
       --profile-version "$version" --deliberation-window --recall-appraisals --reply-notifications)
rid="v$version-y$year-gpa-s42"
out=artifacts/fmp-peer-choice-3
mkdir -p "$out"
step() { local name=$1; shift; if "$@" > "artifacts/$name-$SLURM_JOB_ID.log" 2>&1; then echo "$name completed"; else echo "$name failed"; exit 1; fi; }
step "$rid"          bash scripts/peer-choice-3.slurm network   "$rid" "${flags[@]}"
step "$rid-control"  bash scripts/peer-choice-3.slurm isolation "$rid-control" --baseline "$rid" "${flags[@]}"
step "$rid-advice-limit12" bash scripts/peer-choice-3.slurm peer-advice "$rid-advice-limit12" "$out/$rid/study.sqlite" --reply-slots 12
PYTHONPATH=. "$app" verify_advice.py "$out/$rid-advice-limit12"
echo "$rid all stages verified"
