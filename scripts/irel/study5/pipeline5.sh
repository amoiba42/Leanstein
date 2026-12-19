#!/bin/bash
# Study 5 pipeline (prereg5/analysis_plan.md): condition K on the main split, one job per (model, seed), then
# re-verification of every success and prereg5/analysis/analyze.py. Detached, from the study 5 folder:
#   setsid nohup jobs/pipeline5.sh > jobs/logs/pipeline5.out 2>&1 < /dev/null &
# One worker per allowed device takes the next queued job whose model fits in the device's free memory. A failed job
# goes back to the queue (at most 20 tries per job). Re-running resumes: done jobs are skipped.
export PYTHONDONTWRITEBYTECODE=1
set -uo pipefail
D=/scratch/inesh/pig_s5/code; L=$D/jobs/logs; Q=$D/jobs/queue
PY=/scratch/inesh/Leanstein/.venv/bin/python
. /scratch/inesh/irel_jobs/env.sh
export PRL_PREREG=prereg5
cd $D
mkdir -p $L $Q
log() { echo "$(date '+%F %T') $*" | tee -a $L/pipeline5.log; }
# parallel slots (speed only) and free MiB needed when a job starts
declare -A W=([qwen3.5-2b]=8 [qwen3.5-4b]=8 [qwen3.5-9b]=8 [qwen3.5-35b-a3b]=8)
declare -A NEED=([qwen3.5-2b]=6000 [qwen3.5-4b]=8000 [qwen3.5-9b]=12000 [qwen3.5-35b-a3b]=26000)
declare -A TAG=([qwen3.5-2b]=2b [qwen3.5-4b]=4b [qwen3.5-9b]=9b [qwen3.5-35b-a3b]=35b)
GPU0=GPU-decb84a6-1ebf-1c9d-c6e4-512623474741; DEV0=MIG-def14cbb-599b-58f4-9cef-4befe9ff8506; DEV1=MIG-b35fcf93-7118-5556-80c8-9d7e3da575a3
free_mib() { nvidia-smi -i 1 2>/dev/null | awk -v gi="$1" '$1=="|" && $2=="1" && $3==gi && $5 ~ /^[01]$/ && $7 ~ /MiB$/ {u=$7; t=$9; gsub("MiB","",u); gsub("MiB","",t); print t-u; exit}'; }
free_dev() { case $1 in
  $GPU0) nvidia-smi -i 0 --query-gpu=memory.total,memory.used --format=csv,noheader,nounits | awk -F', ' '{print $1-$2}' ;;
  $DEV0) free_mib 1 ;; $DEV1) free_mib 2 ;; esac; }
add_job() { [ -f $L/$1.done ] || [ -f $Q/$1.claimed ] || echo "$1 $2 $3" > $Q/$1.job; }
pop_job_fitting() { exec 9>$Q/.lock; flock 9; local f m
  for f in $(ls $Q/*.job 2>/dev/null); do m=$(awk '{print $2}' "$f")
    if [ "$1" -ge "${NEED[$m]}" ] 2>/dev/null; then mv "$f" "${f%.job}.claimed"; cat "${f%.job}.claimed"; break; fi
  done; flock -u 9; }
worker() { local dev=$1 port=$2 job name model seed st tries
  while :; do
    if [ -z "$(ls $Q/*.job 2>/dev/null)" ]; then
      [ -z "$(ls $Q/*.claimed 2>/dev/null)" ] && return 0; sleep 120; continue; fi
    [ -f $D/jobs/STOP ] && { log "STOP present, worker $dev exits"; return 0; }
    job=$(pop_job_fitting "$(free_dev $dev)"); [ -z "$job" ] && { sleep 120; continue; }
    read -r name model seed <<< "$job"
    log "start $name on $dev port $port (free $(free_dev $dev) MiB)"
    ( export CUDA_VISIBLE_DEVICES=$dev PRL_LMSTUDIO_URL=http://127.0.0.1:$port
      echo "==== $(date '+%F %T') job=$name dev=$dev llama=$(cat /scratch/inesh/llama.cpp/COMMIT) code=$(cat CODE_SHA256)"
      $PY -c 'import sys; from prl.cli import main; sys.exit(main())' --lean-workers 6 run --study $name --split main \
        --models $model --conditions K --seeds $seed --run-workers ${W[$model]}; st=$?
      PRL_LMSTUDIO_URL=http://127.0.0.1:$port lms unload --all || true; exit $st ) >> $L/$name.log 2>&1
    st=$?
    if [ $st = 0 ]; then touch $L/$name.done; rm -f $Q/$name.claimed; log "done $name"
    else tries=$(( $(cat $L/$name.tries 2>/dev/null || echo 0) + 1 )); echo $tries > $L/$name.tries
      if [ $tries -lt 20 ]; then mv $Q/$name.claimed $Q/$name.job; log "$name exit $st on $dev, requeued (try $tries)"
      else rm -f $Q/$name.claimed; log "$name FAILED 20 times"; fi
      sleep 300; fi
  done; }
log "pipeline5 start; code $(cat CODE_SHA256); prereg5 freeze $($PY -c 'from prl.prereg import freeze_status; print(freeze_status())')"
for m in qwen3.5-2b qwen3.5-4b qwen3.5-9b; do for s in 11 23 37; do add_job s5-${TAG[$m]}-s$s $m $s; done; done
add_job s5-35b-s11 qwen3.5-35b-a3b 11
worker $DEV1 1302 & worker $DEV0 1301 & worker $GPU0 1300 &
wait
if ls $L/*.done >/dev/null 2>&1 && [ $(ls $L/s5-*.done | wc -l) -ge 9 ]; then
  log "start reverify"; $PY scripts/reverify.py --studies $(ls -d runs/s5-* | xargs -n1 basename | paste -sd,) --threads 16 --out results/reverify_study5 >> $L/reverify.log 2>&1 \
    && $PY scripts/reverify.py --summary --out results/reverify_study5 >> $L/reverify.log 2>&1 && log "done reverify"
  $PY prereg5/analysis/analyze.py --k 'runs/s5-*' --study3 /scratch/inesh/pig_vb/code/runs >> $L/analysis.log 2>&1 && log "done analysis"
fi
log "S5_DONE"
