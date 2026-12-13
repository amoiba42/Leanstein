#!/bin/bash
# Study 2 (prereg2). Usage: run_job2.sh NAME PORT -- <prl run args...>
# Same as study 1's run_job.sh, but runs in /scratch/inesh/pig_study2 (its own runs/ and cache/, so the frozen
# study 1 checkout /scratch/inesh/Leanstein is never written) with PRL_PREREG=prereg2. Re-running resumes.
set -euo pipefail
NAME=$1; PORT=$2; shift 3
. /scratch/inesh/irel_jobs/env.sh
export PRL_LMSTUDIO_URL=http://127.0.0.1:$PORT
export PRL_PREREG=prereg2
S2=/scratch/inesh/pig_study2
echo "==== $(date '+%F %T') job=$NAME port=$PORT host=$(hostname) prereg=$PRL_PREREG"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
nvidia-smi -L | grep MIG-def14cbb
echo "slice=$CUDA_VISIBLE_DEVICES llama=$(cat /scratch/inesh/llama.cpp/COMMIT) code=$(cat $S2/CODE_SHA256)"
cd $S2
status=0; /scratch/inesh/Leanstein/.venv/bin/python -c 'import sys; from prl.cli import main; sys.exit(main())' \
  --lean-workers 6 run "$@" || status=$?
lms unload --all || true
echo "==== $(date '+%F %T') job=$NAME exit=$status"
