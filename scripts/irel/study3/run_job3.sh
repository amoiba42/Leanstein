#!/bin/bash
# Study 3 (prereg3, VeriBench). Usage: run_job3.sh NAME PORT -- <prl run args...>
# Runs in /scratch/inesh/pig_vb/code (its own data/, runs/ and cache/; study 1 and study 2 folders are never
# written) with PRL_PREREG=prereg3. Re-running resumes.
set -euo pipefail
NAME=$1; PORT=$2; shift 3
. /scratch/inesh/irel_jobs/env.sh
export PRL_LMSTUDIO_URL=http://127.0.0.1:$PORT
export PRL_PREREG=prereg3
S3=/scratch/inesh/pig_vb/code
echo "==== $(date '+%F %T') job=$NAME port=$PORT host=$(hostname) prereg=$PRL_PREREG"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
nvidia-smi -L | grep MIG-def14cbb
echo "slice=$CUDA_VISIBLE_DEVICES llama=$(cat /scratch/inesh/llama.cpp/COMMIT) code=$(cat $S3/CODE_SHA256)"
cd $S3
status=0; /scratch/inesh/Leanstein/.venv/bin/python -c 'import sys; from prl.cli import main; sys.exit(main())' \
  --lean-workers 6 run "$@" || status=$?
lms unload --all || true
echo "==== $(date '+%F %T') job=$NAME exit=$status"
