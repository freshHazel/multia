#!/usr/bin/env bash
set -eu
cd "$1"
stage="$2"
rid="$3"
exec 9>".submit-$rid.lock"
flock -x 9
entry="artifacts/$rid.job"
if [[ -s "$entry" ]]; then cat "$entry";exit;fi
allocation=()
args=()
dependency=()
case "$stage" in
  network-required) stage=network; args=(--require-deadline-choice);;
  isolation) args=(--baseline natural30-five-day-s42);;
  isolation-required) stage=isolation; args=(--baseline natural30-required-deadline-five-day-s42 --require-deadline-choice);;
  smoke-v2) stage=pilot; args=(--require-deadline-choice --appraisal-v2 --seed 7);;
  smoke-v2-retry) stage=pilot; allocation=(--partition=gpudebug --qos=gpudebug --time=01:00:00); args=(--require-deadline-choice --appraisal-v2 --seed 11);;
  network-v2) allocation=(--partition=gpu3090 --qos=4gpus); stage=network; args=(--require-deadline-choice --appraisal-v2);;
  isolation-v2)
    allocation=(--partition=gpu3090 --qos=4gpus)
    stage=isolation
    base=natural30-required-appraisal-v2-five-day-s42
    natural_job=$(cat "artifacts/$base.job")
    [[ "$natural_job" =~ ^[0-9]+$ ]]
    dependency=(--dependency="afterok:$natural_job" --kill-on-invalid-dep=yes)
    args=(--require-deadline-choice --appraisal-v2 --baseline "$base")
    ;;
esac
if [[ -f "artifacts/fmp-peer-choice-3/$rid/study.sqlite" ]];then args+=(--resume);fi
job=$(sbatch --parsable "${allocation[@]}" "${dependency[@]}" --job-name="$rid" --export="ALL,FMP_STUDY_CHECKOUT=$PWD,FMP_CODE_COMMIT=$4" --output="$PWD/artifacts/%x-%j.log" scripts/peer-choice-3.slurm "$stage" "$rid" "${args[@]}")
printf '%s\n' "$job" > "$entry.part"
mv "$entry.part" "$entry"
cat "$entry"
