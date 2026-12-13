#!/bin/bash
#SBATCH --job-name=fmp-peer-choice-3
#SBATCH --partition=sat3090
#SBATCH --account=bozhao_fmp
#SBATCH --qos=sat4gpus
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=6
#SBATCH --mem=48G
#SBATCH --time=04:00:00
set -euo pipefail
stage=${1:?Use pilot, network or isolation}
case "$stage" in pilot|network|isolation|partner-submission|partner-confirmation|message-submission|message-panel|peer-advice) ;; *) exit 2;; esac
rid=${2:?Supply a version-three run ID}
shift 2
cd "${FMP_STUDY_CHECKOUT:?Use the reviewed version-three checkout}"
stack=${FMP_STACK_DIR:-/gpfs/work/int/zhiruifan20/fmp-llm}
app="$stack/envs/fmp-app-py312/bin/python"
server="$stack/envs/vllm085/bin/python"
weights="$stack/models/Qwen3-14B-AWQ"
port=$((20000 + SLURM_JOB_ID % 30000))
export FMP_ENDPOINT="http://127.0.0.1:$port" FMP_PROVIDER=vllm FMP_MODEL=Qwen3-14B-AWQ
FMP_MODEL_REVISION=$(cat "$weights/FMP_REVISION")
export FMP_MODEL_REVISION HF_HUB_OFFLINE=1
export FMP_GPU="$(nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader)"
export FMP_BACKEND_VERSION="$("$server" -c 'from importlib.metadata import version; print(version("vllm"))')"
mkdir -p artifacts/fmp-peer-choice-3
"$server" -m vllm.entrypoints.openai.api_server --model "$weights" --served-model-name "$FMP_MODEL" --host 127.0.0.1 --port "$port" --dtype half --max-model-len 8192 --gpu-memory-utilization .88 --max-num-seqs 2 --enforce-eager > "artifacts/fmp-peer-choice-3/server-$SLURM_JOB_ID.log" 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
for _ in {1..180}; do
  kill -0 "$pid"
  if curl -fsS "$FMP_ENDPOINT/health" >/dev/null 2>&1; then break; fi
  sleep 5
done
curl -fsS "$FMP_ENDPOINT/health" >/dev/null
if [[ "$stage" == peer-advice ]]; then
  "$app" -m backend.peer_choice.peer_advice_submission "${1:?Supply the completed network archive}" "artifacts/fmp-peer-choice-3/$rid" "${@:2}"
  exit 0
fi
if [[ "$stage" == message-panel ]]; then
  "$app" -m backend.peer_choice.message_panel "${1:?Supply the completed network archive}" "artifacts/fmp-peer-choice-3/$rid"
  exit 0
fi
if [[ "$stage" == message-submission ]]; then
  archive=${1:?Supply the completed network archive}
  "$app" -m backend.peer_choice.message_submission "$archive" "artifacts/fmp-peer-choice-3/$rid"
  "$app" -m backend.peer_choice.message_panel "$archive" "artifacts/fmp-peer-choice-3/$rid-panel"
  exit 0
fi
if [[ "$stage" == partner-confirmation ]]; then
  "$app" -m backend.peer_choice.partner_confirmation "${1:?Supply the network archive}" "${2:?Supply the partner experiment folder}"
  exit 0
fi
if [[ "$stage" == partner-submission ]]; then
  archive=${1:?Supply a completed network archive}
  output="artifacts/fmp-peer-choice-3/$rid"
  "$app" -m backend.peer_choice.partner_submission "$archive" "$output"
  "$app" -m backend.peer_choice.partner_decision "$archive" "$output"
  "$app" -m backend.peer_choice.partner_confirmation "$archive" "$output"
  exit 0
fi
"$app" -m backend.peer_choice "$stage" "$rid" --workers 2 "$@"

"$app" scripts/verify-peer-choice-3.py "$rid"
if [[ " $* " == *" --submission-evidence "* ]] || [[ ${FMP_REVIEW_RUN:-0} == 1 ]]; then
  "$app" review_run.py "$rid"
fi
