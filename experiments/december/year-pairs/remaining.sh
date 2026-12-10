#!/usr/bin/env bash
set -euo pipefail
# Group the remaining conditions into five GPU allocations; every call has its own database.
case "$1" in
  reference) tasks=('v4 archived 3' 'v2 original 3');;
  mixed) tasks=('v2-direct original mixed' 'v2-clarify original mixed');;
  gpa-graph) tasks=('v2-direct gpa 3' 'v2-clarify gpa 3');;
  gpa-v2) tasks=('v2 gpa 3');;
  gpa-main) tasks=('v3 gpa 3' 'v4 gpa 3');;
  *) exit 2;;
esac
for task in "${tasks[@]}"; do
    read -r v scenario y <<< "$task"
    if [[ ${2:-} == list ]]; then printf '%s\t%s\t%s\n' "$v" "$scenario" "$y"; continue; fi
    bash tools/run.sh "$v" "$scenario" "$y"
done
