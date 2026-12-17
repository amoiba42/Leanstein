#!/bin/bash
# Study 4 pipeline (prereg4/analysis_plan.md). Run once, detached, after `prl freeze` with PRL_PREREG=prereg4:
#   setsid nohup jobs/pipeline4.sh > jobs/logs/pipeline4.out 2>&1 &
# 1. pilot: every arm on the pilot split (Cn/Cf/Pn/Pf, seeds 11, 23, 37)
# 2. prediction: prereg4/analysis/predict.py, then WAIT until jobs/PREDICTIONS_PUSHED exists (it is created only
#    after results/study4/predictions.json has been committed and pushed to GitHub)
# 3. main: every arm on the main split, one job per (arm, seed)
# 4. re-verification of every main success, then prereg4/analysis/analyze.py
# One worker per allowed device takes the next queued job whose model fits in its free memory. Re-running resumes:
# finished jobs are skipped and unfinished ones continue in their own study folder.
# no bytecode caches: a __pycache__ folder inside prereg4/ breaks the freeze check
export PYTHONDONTWRITEBYTECODE=1
set -uo pipefail
S4=/scratch/inesh/pig_s4/code; L=$S4/jobs/logs; Q=$S4/jobs/queue
PY=/scratch/inesh/Leanstein/.venv/bin/python
. /scratch/inesh/irel_jobs/env.sh
export PRL_PREREG=prereg4
cd $S4
mkdir -p $L $Q
log() { echo "$(date '+%F %T') $*" | tee -a $L/pipeline4.log; }
# parallel slots (= --run-workers) and free memory needed per model, from the smoke tests on 2026-12-16:
# Gemma 5.0 GB and Phi-4-mini 11.3 GB with 8 slots of 8192 tokens; DeepSeek-Prover-V2-7B has no grouped-query
# attention (3840 MiB of KV cache per slot) plus 4.2 GB of weights, so it gets 3 slots. Slots change speed only.
declare -A W=([gemma-4-e4b-it]=8 [phi-4-mini-instruct]=8 [deepseek-prover-v2-7b]=3)
declare -A NEED=([gemma-4-e4b-it]=8000 [phi-4-mini-instruct]=14000 [deepseek-prover-v2-7b]=19000)
GPU0=GPU-decb84a6-1ebf-1c9d-c6e4-512623474741   # GPU 0, whole card
DEV0=MIG-def14cbb-599b-58f4-9cef-4befe9ff8506   # GPU 1, MIG device 0 (GPU instance 1)
DEV1=MIG-b35fcf93-7118-5556-80c8-9d7e3da575a3   # GPU 1, MIG device 1 (GPU instance 2)
declare -A TAG=([gemma-4-e4b-it]=gemma [phi-4-mini-instruct]=phi [deepseek-prover-v2-7b]=dsp)
MODELS="gemma-4-e4b-it phi-4-mini-instruct deepseek-prover-v2-7b"

# free MiB on GPU 1's MIG device with GPU-instance id $1 (the parser used by study 3's lane_large.sh)
free_mib() { nvidia-smi -i 1 2>/dev/null | awk -v gi="$1" '$1=="|" && $2=="1" && $3==gi && $5 ~ /^[01]$/ && $7 ~ /MiB$/ {u=$7; t=$9; gsub("MiB","",u); gsub("MiB","",t); print t-u; exit}'; }
free_dev() {  # free MiB on an allowed device
  case $1 in
    $GPU0) nvidia-smi -i 0 --query-gpu=memory.total,memory.used --format=csv,noheader,nounits | awk -F', ' '{print $1-$2}' ;;
    $DEV0) free_mib 1 ;;
    $DEV1) free_mib 2 ;;
  esac
}

# job file: one line "NAME MODEL SPLIT SEEDS"; a job is done when $L/NAME.done exists
add_job() { [ -f $L/$1.done ] || echo "$1 $2 $3 $4" > $Q/$1.job; }
pop_job_fitting() {  # claim the first queued job whose model fits in $1 MiB; prints its content
  exec 9>$Q/.lock; flock 9
  local f m
  for f in $(ls $Q/*.job 2>/dev/null); do
    m=$(awk '{print $2}' "$f")
    if [ "$1" -ge "${NEED[$m]}" ] 2>/dev/null; then mv "$f" "${f%.job}.claimed"; cat "${f%.job}.claimed"; break; fi
  done
  flock -u 9
}
worker() {  # device port
  local dev=$1 port=$2 job name model split seeds
  while :; do
    [ -z "$(ls $Q/*.job 2>/dev/null)" ] && return 0
    job=$(pop_job_fitting "$(free_dev $dev)")
    [ -z "$job" ] && { sleep 120; continue; }
    read -r name model split seeds <<< "$job"
    log "start $name on $dev port $port (free $(free_dev $dev) MiB)"
    SLICE=$dev $S4/jobs/run_job4.sh $name $port -- --study ${name//_/-} --split $split --models $model \
      --conditions Cn,Cf,Pn,Pf --seeds $seeds --run-workers ${W[$model]} >> $L/$name.log 2>&1
    if tail -1 $L/$name.log | grep -q "exit=0"; then touch $L/$name.done; rm -f $Q/$name.claimed; log "done $name"
    else
      echo x >> $Q/$name.fails
      if [ "$(wc -l < $Q/$name.fails)" -ge 3 ]; then log "$name FAILED 3 times; given up"; mv $Q/$name.claimed $Q/$name.failed
      else log "$name FAILED on $dev; requeued"; mv $Q/$name.claimed $Q/$name.job; sleep 300; fi
    fi
  done
}
run_queue() {
  rm -f $Q/*.claimed
  worker $GPU0 1281 & sleep 30
  worker $DEV0 1282 & sleep 30
  worker $DEV1 1283 &
  wait
}

log "pipeline4 start; code $(cat CODE_SHA256); prereg4 freeze $($PY -c 'from prl.prereg import freeze_status; print(freeze_status())')"
$PY -c 'import sys; from prl.prereg import freeze_status; sys.exit(0 if freeze_status()[0] else 1)' || { log "prereg4 not frozen"; exit 1; }

# 1. pilot
for m in $MODELS; do add_job s4_pilot_${TAG[$m]} $m pilot 11,23,37; done
run_queue
for m in $MODELS; do [ -f $L/s4_pilot_${TAG[$m]}.done ] || { log "pilot ${TAG[$m]} not done"; exit 1; }; done
log "pilots done"

# 2. prediction
[ -f results/study4/predictions.json ] || $PY prereg4/analysis/predict.py --pilot 'runs/s4-pilot-*' >> $L/predict.log 2>&1 \
  || { log "predict FAILED"; exit 1; }
log "predictions written: $(sha256sum results/study4/predictions.json | cut -c1-16); waiting for jobs/PREDICTIONS_PUSHED"
until [ -f jobs/PREDICTIONS_PUSHED ]; do sleep 120; done
log "predictions pushed: $(cat jobs/PREDICTIONS_PUSHED)"

# 3. main
for m in $MODELS; do for s in 11 23 37; do add_job s4_main_${TAG[$m]}_s$s $m main $s; done; done
run_queue
for m in $MODELS; do for s in 11 23 37; do [ -f $L/s4_main_${TAG[$m]}_s$s.done ] || { log "main ${TAG[$m]} s$s not done"; exit 1; }; done; done
log "main done"

# 4. re-verification and analysis
$PY scripts/reverify.py --studies $(ls -d runs/s4-main-* | xargs -n1 basename | paste -sd,) --threads 16 \
  --out results/reverify_study4 >> $L/reverify4.log 2>&1 \
  && $PY scripts/reverify.py --summary --out results/reverify_study4 >> $L/reverify4.log 2>&1 || { log "reverify FAILED"; exit 1; }
log "done reverify"
$PY prereg4/analysis/analyze.py --main 'runs/s4-main-*' >> $L/analyze4.log 2>&1 || { log "analyze FAILED"; exit 1; }
log "S4_DONE"
