#!/bin/bash
set -euo pipefail
# Run in the new release directory. Receipts prevent accidental double submission.
test ! -e jobs.tsv
printf 'job\tversion\tscenario\tyear\n' > jobs.tsv
submit() {
    local ver=$1 scenario=$2 year=$3 dep=${4:-} id
    local opts=(--parsable --partition=sat3090 --qos=sat4gpus --account=bozhao_fmp --gres=gpu:1 --cpus-per-task=6 --mem=48G --time=24:00:00
        --job-name="pair-$ver-$scenario-$year" --output="$PWD/%x-%j.log")
    if [[ -n $dep ]]; then opts+=(--dependency="afterok:$dep" --kill-on-invalid-dep=yes); fi
    id=$(sbatch "${opts[@]}" tools/run.sh "$ver" "$scenario" "$year")
    printf '%s\t%s\t%s\t%s\n' "$id" "$ver" "$scenario" "$year" >> jobs.tsv
    echo "$id"
}
for y in 2 3; do
    for v in v2-direct v2-clarify v3 v4; do submit "$v" archived "$y"; done
    submit v2 original "$y"
done
for v in v2-direct v2-clarify; do submit "$v" original mixed; done
direct=$(submit v2-direct gpa 3)
submit v2-clarify gpa 3 "$direct"
for v in v2 v3 v4; do submit "$v" gpa 3; done
