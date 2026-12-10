#!/bin/bash
#SBATCH --job-name=fmp-year-gpa
#SBATCH --array=2-3
#SBATCH --partition=sat3090
#SBATCH --account=bozhao_fmp
#SBATCH --qos=sat4gpus
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=6
#SBATCH --mem=48G
#SBATCH --time=24:00:00
# 补跑 B：带年级 GPA 偏好的 v4，一个年级一个作业：sbatch run-year-gpa.sh 2 / 3
# 每个年级依次跑：自然组 → 独立组 → 30 人全员答复 → 随机 12 人答复，最后逐人核验。
set -euo pipefail
year=${SLURM_ARRAY_TASK_ID:-${1:?academic year 2 or 3}}
if [[ -d "${FMP_STUDY_CHECKOUT:?release path}/../release-paired-r1" ]]; then
    export FMP_STUDY_CHECKOUT="$FMP_STUDY_CHECKOUT/../release-paired-r1"
fi
cd "$FMP_STUDY_CHECKOUT"
export FMP_CODE_COMMIT="paired-r1-$(sha256sum SOURCE.sha256 | cut -c1-16)"
app=${FMP_APP_PYTHON:-/gpfs/work/int/zhiruifan20/fmp-llm/envs/fmp-app-py312/bin/python}
sha256sum --quiet -c SOURCE.sha256
"$app" check_paired_years.py
flags=(--academic-year "$year" --cohort "year$year" --require-deadline-choice --appraisal-v2
       --profile-version 4 --deliberation-window --recall-appraisals --reply-notifications)
rid="v4-y$year-gpa-s42"
out=artifacts/fmp-peer-choice-3
mkdir -p "$out"
step() { local name=$1; shift; if "$@" > "artifacts/$name-$SLURM_JOB_ID.log" 2>&1; then echo "$name completed"; else echo "$name failed"; exit 1; fi; }
step "$rid"          bash scripts/peer-choice-3.slurm network   "$rid" "${flags[@]}"
step "$rid-control"  bash scripts/peer-choice-3.slurm isolation "$rid-control" --baseline "$rid" "${flags[@]}"
step "$rid-advice"   bash scripts/peer-choice-3.slurm peer-advice "$rid-advice" "$out/$rid/study.sqlite"
step "$rid-advice-limit12" bash scripts/peer-choice-3.slurm peer-advice "$rid-advice-limit12" "$out/$rid/study.sqlite" --reply-slots 12
PYTHONPATH=. "$app" verify_advice.py "$out/$rid-advice"
PYTHONPATH=. "$app" verify_advice.py "$out/$rid-advice-limit12"
"$app" check_year_outputs.py "$year"
echo "$rid all stages verified"
