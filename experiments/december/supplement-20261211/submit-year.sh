#!/bin/bash
# Submit from the release parent when a normal SAT quota slot is available.
set -euo pipefail
year=$1
case "$year" in 2|3) ;; *) exit 2;; esac
exec 9>"submit-y$year.lock"
flock -x 9
receipt="gpu-y$year.job"
if [[ -s $receipt ]]; then cat "$receipt"; exit 0; fi
export FMP_STUDY_CHECKOUT="$PWD/release"
export FMP_CODE_COMMIT=supplement-2ed693e-year-gpa
job=$(sbatch --parsable --job-name="v4-survey-gpa-y$year" --output="$PWD/%x-%j.log" run-year-gpa.sh "$year")
printf '%s\n' "$job" > "$receipt"
echo "$job"
