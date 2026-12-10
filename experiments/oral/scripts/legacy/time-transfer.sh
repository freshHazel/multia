#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
host=${FMP_SSH_ALIAS:-myxjtluserver}
remote=/gpfs/work/int/zhiruifan20/fmp
case ${1:-} in
deploy)
 files=(backend/{__init__,domain,decision}.py backend/interaction/{__init__,__main__,design,population,runtime,analysis,inference,context,verify,natural,interface,peer,student_view,opportunities,request_audit,snapshot_study}.py scripts/time.slurm scripts/r5-batch.slurm)
 release=$(shasum -a 256 "${files[@]}" | shasum -a 256 | cut -c1-16)
 target="$remote/time-code/$release"
 ssh -o BatchMode=yes "$host" "mkdir -p $target $remote/artifacts/hpc"
 rsync -acR "${files[@]}" "$host:$target/"
 echo "From $remote use sbatch --export=ALL,FMP_TIME_RELEASE=$release time-code/$release/scripts/time.slurm pilot RUN_ID 42 4"
 ;;
fetch)
 id=${2:?supply a completed run id}
 [[ "$id" =~ ^[a-zA-Z0-9_-]+$ ]] || exit 2
 mkdir -p artifacts/time/hpc
 tmp=$(mktemp "artifacts/time/hpc/.verify-XXXXXX")
 trap 'unlink "$tmp" 2>/dev/null || true' EXIT
 rsync -ac "$host:$remote/artifacts/time/$id.json" "$tmp"
 .venv/bin/python -m backend.interaction.verify "$tmp"
 if [[ -e "artifacts/time/hpc/$id.json" ]]; then cmp "$tmp" "artifacts/time/hpc/$id.json"; else ln "$tmp" "artifacts/time/hpc/$id.json"; fi
 ;;
*) exit 2;;
esac
