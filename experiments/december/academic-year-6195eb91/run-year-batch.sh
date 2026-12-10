#!/bin/bash
set -euo pipefail
year=${1:?academic year}
shift
root=${FMP_YEAR_ROOT:?academic year release}
export FMP_CODE_COMMIT=source-academic-year-6195eb91
export FMP_APP_PYTHON=/gpfs/work/int/zhiruifan20/fmp/course-choice-30/advice-v2-9a940204/graph/venv/bin/python
failed=0
for version in "$@"; do
    rid="$version-y$year-s42"
    tree=main
    case "$version" in
        v2-direct) tree=graph; args=(--advice-mode direct);;
        v2-clarify) tree=graph; args=(--advice-mode clarify --opening-file "artifacts/fmp-peer-choice-3/v2-direct-y$year-s42/year-opening.json");;
        v3|v4) args=(--profile-version "${version#v}" --deliberation-window --recall-appraisals --reply-notifications);;
        *) exit 2;;
    esac
    cd "$root/$tree"
    export FMP_STUDY_CHECKOUT="$PWD"
    if ! bash scripts/peer-choice-3.slurm network "$rid" --academic-year "$year" --require-deadline-choice --appraisal-v2 "${args[@]}" > "artifacts/$rid-network-$SLURM_JOB_ID.log" 2>&1; then
        echo "$rid network failed"; failed=1; continue
    fi
    cd "$root/main"
    export FMP_STUDY_CHECKOUT="$PWD"
    if ! bash scripts/peer-choice-3.slurm peer-advice "$rid-advice" "$root/$tree/artifacts/fmp-peer-choice-3/$rid/study.sqlite" > "artifacts/$rid-advice-$SLURM_JOB_ID.log" 2>&1; then
        echo "$rid advice failed"; failed=1; continue
    fi
    echo "$rid completed"
done
exit "$failed"
