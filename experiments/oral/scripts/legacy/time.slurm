#!/bin/bash
#SBATCH --job-name=fmp-time
#SBATCH --partition=sat3090
#SBATCH --account=bozhao_fmp
#SBATCH --qos=sat4gpus
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=6
#SBATCH --mem=48G
#SBATCH --time=04:00:00
#SBATCH --output=artifacts/hpc/time-%j.log
set -euo pipefail
stage=${1:?Specify a process simulation stage}
rid=${2:?Specify run ID}
seed=${3:-42}
[[ "$rid" =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}$ ]] || exit 2
cd "${FMP_PROJECT_DIR:-/gpfs/work/int/zhiruifan20/fmp}"
stack=${FMP_STACK_DIR:-/gpfs/work/int/zhiruifan20/fmp-llm}
app="$stack/envs/fmp-app-py312/bin/python"
server="$stack/envs/vllm085/bin/python"
weights="$stack/models/Qwen3-14B-AWQ"
: "${SLURM_JOB_ID:?Run under Slurm}"
port=$((20000 + SLURM_JOB_ID % 30000))
export FMP_ENDPOINT="http://127.0.0.1:$port/v1" FMP_MODEL=Qwen3-14B-AWQ
export HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
FMP_MODEL_REVISION=$(cat "$weights/FMP_REVISION")
export FMP_MODEL_REVISION
case "$stage" in pilot|network|isolation|sensitivity|exposure) ;; *) exit 2;; esac
work="artifacts/time/.work/$rid"
published="artifacts/time/$rid.json"
[[ ! -e "$published" ]] || { echo "Stable run already exists"; exit 1; }
mkdir -p "$work" artifacts/hpc
printf 'INCOMPLETE\n' > "$work/status"
log="artifacts/hpc/time-model-$SLURM_JOB_ID.log"
date -u
scontrol show job "$SLURM_JOB_ID" -o
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
"$server" -m vllm.entrypoints.openai.api_server --model "$weights" --served-model-name "$FMP_MODEL" --host 127.0.0.1 --port "$port" --dtype half --max-model-len 8192 --gpu-memory-utilization .88 --max-num-seqs 2 --enforce-eager > "$log" 2>&1 &
model_pid=$!
nvidia-smi --query-gpu=timestamp,name,utilization.gpu,memory.used,memory.total --format=csv -l 10 > "artifacts/hpc/time-gpu-$SLURM_JOB_ID.csv" &
monitor_pid=$!
trap 'kill "$model_pid" "$monitor_pid" 2>/dev/null || true' EXIT
ready=0
for i in $(seq 1 180); do
  kill -0 "$model_pid" || { tail -35 "$log"; exit 1; }
  if curl -fsS "http://127.0.0.1:$port/health" >/dev/null 2>&1; then ready=1; break; fi
  sleep 5
done
[[ "$ready" == 1 ]] || { echo 'Model failed readiness'; exit 1; }
echo "Model ready at $(date -u), load time ${SECONDS}s"
release=${FMP_TIME_RELEASE:?Use the release identifier from deploy}
[[ "$release" =~ ^[a-f0-9]{16}$ ]] || exit 2
export PYTHONPATH="$PWD/time-code/$release"
export FMP_GPU="$(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader)"
export FMP_VLLM_VERSION="$("$server" -c 'from importlib.metadata import version;print(version("vllm"))')"
extra=(--days "${FMP_DAYS:-14}")
if [[ ${FMP_REQUIRED_CHOICE:-0} == 1 ]]; then extra+=(--required-choice); fi
if [[ ${FMP_RESUME:-0} == 1 ]]; then extra+=(--resume); fi
if [[ "$stage" == pilot || "$stage" == network ]]; then
 if [[ -n "${FMP_COUNT:-}" ]]; then extra+=(--count "$FMP_COUNT"); fi
else
 baseline=${5:?Specify baseline run ID}
 [[ "$baseline" =~ ^[a-zA-Z0-9_-]+$ ]] || exit 2
 extra+=(--baseline "artifacts/time/$baseline.json")
fi
if [[ "$stage" == sensitivity ]]; then extra+=(--contact-intensity "${6:?Specify intensity}"); fi
if [[ "$stage" == exposure ]]; then extra+=(--exposure-arm "${6:?Specify exposure arm}"); fi
"$app" -P -m backend.interaction "$stage" "$work/$rid.sqlite" --seed "$seed" --budget "${4:-8}" "${extra[@]}"
"$app" -P -m backend.interaction.verify "$work/$rid.json" > "$work/validation.json"
ln "$work/$rid.json" "$published"
printf 'COMPLETE\n' > "$work/status"
