#!/bin/bash
# Study 3 (prereg3, VeriBench), on a chosen device. Usage: SLICE=<uuid> run_job3_slice.sh NAME PORT -- <prl run args...>.
# Same as run_job3.sh except that SLICE overrides env.sh's CUDA_VISIBLE_DEVICES. Allowed: GPU 0 (whole card; the user
# confirmed on 2026-12-11 that we may use it) and GPU 1's two 2g.48gb slices.
# Runs in /scratch/inesh/pig_vb/code (its own data/, runs/ and cache/; study 1 and study 2 folders are never
# written) with PRL_PREREG=prereg3. Re-running resumes.
set -euo pipefail
NAME=$1; PORT=$2; shift 3
. /scratch/inesh/irel_jobs/env.sh
case "${SLICE:-}" in
  GPU-decb84a6-1ebf-1c9d-c6e4-512623474741|MIG-def14cbb-599b-58f4-9cef-4befe9ff8506|MIG-b35fcf93-7118-5556-80c8-9d7e3da575a3)
    export CUDA_VISIBLE_DEVICES=$SLICE ;;
  *) echo "SLICE must be GPU 0 or one of GPU 1's two 2g.48gb slices"; exit 2 ;;
esac
export PRL_LMSTUDIO_URL=http://127.0.0.1:$PORT
export PRL_PREREG=prereg3
S3=/scratch/inesh/pig_vb/code
echo "==== $(date '+%F %T') job=$NAME port=$PORT host=$(hostname) prereg=$PRL_PREREG"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
nvidia-smi -L | grep "$CUDA_VISIBLE_DEVICES"
echo "slice=$CUDA_VISIBLE_DEVICES llama=$(cat /scratch/inesh/llama.cpp/COMMIT) code=$(cat $S3/CODE_SHA256)"
cd $S3
status=0; /scratch/inesh/Leanstein/.venv/bin/python -c 'import sys; from prl.cli import main; sys.exit(main())' \
  --lean-workers 6 run "$@" || status=$?
lms unload --all || true
echo "==== $(date '+%F %T') job=$NAME exit=$status"
