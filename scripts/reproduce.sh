#!/usr/bin/env bash
# Replay the original simulations and verify each matched reply experiment.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root"
build="$root/build"
mkdir -p "$build"
shasum -a 256 -c SHA256SUMS
oral='FMP-experiments/口头答辩实验'
replies='FMP-experiments/HPC_12-09至10/course-choice-30/reply-limit12-893fc393-sat/artifacts/fmp-peer-choice-3'
zstd -dc FMP-experiments-20261210.tar.zst | tar -xf - -C "$build" "$oral/正式实验数据库" "$oral/PPT引用的正式分析" "$replies"
# The original CLI resolves its input as artifacts/fmp-peer-choice-3 under cwd.
mkdir -p "$build/replay"
ln -sfn "$build/$oral/正式实验数据库" "$build/replay/artifacts"
cd "$build/replay"
for arm in natural control; do
    python "$root/experiments/oral/scripts/verify-peer-choice-3.py" "${arm}30-required-appraisal-v2-five-day-s42"
done
python "$root/experiments/oral/scripts/appraisal-v2-report.py" --out "$build/report"
cmp "$build/report/paired.json" "$build/$oral/PPT引用的正式分析/paired.json"
study="$root/experiments/december/reply-limit12-893fc393"
for year in 2 3; do
    for version in v2-direct v2-clarify v3 v4; do
        id="$version-y$year-s42-advice-limit12"
        printf '%s: ' "$id"
        PYTHONPATH="$study" python "$study/verify_advice.py" "$build/$replies/$id"
    done
done
