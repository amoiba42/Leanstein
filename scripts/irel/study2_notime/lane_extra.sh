#!/bin/bash
# Extra lane for the no-time-cap re-run: runs the given jobs (name:model:seed) in parallel with lane.sh, which skips them
# because their .done marker is created before this starts. Success marker: <name>.xdone. Usage: PORT=1296 lane_extra.sh NAME:MODEL:SEED ...
# study 2). Each job goes to whichever allowed device (GPU 0, GPU 1 MIG 0 or 1) has >= NEED MiB free when it starts;
# a job is done only when it exits 0, and re-running the lane resumes. Detached: setsid nohup jobs/lane.sh &
export PYTHONDONTWRITEBYTECODE=1
set -uo pipefail
D=/scratch/inesh/pig_s2nt; L=$D/jobs/logs; PORT=${PORT:?}; NEED=9000; W=8
. /scratch/inesh/irel_jobs/env.sh
export PRL_PREREG=prereg2 PRL_LMSTUDIO_URL=http://127.0.0.1:$PORT
GPU0=GPU-decb84a6-1ebf-1c9d-c6e4-512623474741; DEV0=MIG-def14cbb-599b-58f4-9cef-4befe9ff8506; DEV1=MIG-b35fcf93-7118-5556-80c8-9d7e3da575a3
free_mib() { nvidia-smi -i 1 2>/dev/null | awk -v gi="$1" '$1=="|" && $2=="1" && $3==gi && $5 ~ /^[01]$/ && $7 ~ /MiB$/ {u=$7; t=$9; gsub("MiB","",u); gsub("MiB","",t); print t-u; exit}'; }
free0() { nvidia-smi -i 0 --query-gpu=memory.total,memory.used --format=csv,noheader,nounits | awk -F', ' '{print $1-$2}'; }
log() { echo "$(date '+%F %T') $*" | tee -a $L/lane.log; }
pick() { local a b c; a=$(free_mib 1); b=$(free_mib 2); c=$(free0)
  if [ "${a:-0}" -ge $NEED ]; then echo $DEV0; elif [ "${b:-0}" -ge $NEED ]; then echo $DEV1; elif [ "${c:-0}" -ge $NEED ]; then echo $GPU0; fi; }
job() { # name model seed
  local name=$1 model=$2 seed=$3 dev tries=0
  [ -f $L/$name.xdone ] && { log "skip $name (done)"; return 0; }
  while :; do
    [ -f $D/jobs/STOP ] && { log "STOP present"; exit 0; }
    dev=$(pick); [ -n "$dev" ] && break; sleep 120
  done
  while :; do
    export CUDA_VISIBLE_DEVICES=$dev
    log "start $name on $dev (try $tries)"
    ( cd $D && echo "==== $(date '+%F %T') job=$name dev=$dev llama=$(cat /scratch/inesh/llama.cpp/COMMIT) code=$(cat CODE_SHA256) max_infer_s=$(grep max_infer_s prereg2/study.yaml)" \
      && /scratch/inesh/Leanstein/.venv/bin/python -c 'import sys; from prl.cli import main; sys.exit(main())' --lean-workers 6 run \
         --study $name --split main --models $model --conditions Cn,Cf,Pn,Pf --seeds $seed --run-workers $W --allow-unfrozen ) >> $L/$name.log 2>&1
    st=$?; lms unload --all >> $L/$name.log 2>&1 || true
    if [ $st = 0 ]; then touch $L/$name.xdone; log "done $name"; return 0; fi
    tries=$((tries+1)); log "$name exit $st, retrying ($tries)"; [ $tries -ge 20 ] && { log "$name FAILED 20 times"; exit 1; }
    sleep 300; dev=$(pick); while [ -z "$dev" ]; do sleep 120; dev=$(pick); done
  done
}
log "extra lane started: $*"
for spec in "$@"; do job ${spec//:/ }; done
log "LANE_DONE"
