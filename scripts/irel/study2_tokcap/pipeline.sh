#!/bin/bash
# Completion-cap re-run (prereg2/deviations.md, 2026-12-22): Qwen3.5-4B, Cn/Cf/Pn/Pf, seeds 11/23/37, main split.
# Three workers (GPU 0, GPU 1 MIG 0, GPU 1 MIG 1) take seed jobs from a queue when their device has NEED MiB free; a
# job is done only when it exits 0 and is requeued otherwise (up to 20 tries). Then re-verifies every success and
# runs the study 2 analysis on the re-run. Detached:
#   cd /data/inesh_s2tok && setsid nohup jobs/pipeline.sh > jobs/logs/pipeline.out 2>&1 < /dev/null &
export PYTHONDONTWRITEBYTECODE=1
set -uo pipefail
D=/data/inesh_s2tok; L=$D/jobs/logs; Q=$D/jobs/queue; NEED=16000; W=8
PY=/scratch/inesh/Leanstein/.venv/bin/python
. /scratch/inesh/irel_jobs/env.sh
export PRL_PREREG=prereg2
mkdir -p $L $Q
log() { echo "$(date '+%F %T') $*" | tee -a $L/lane.log; }
GPU0=GPU-decb84a6-1ebf-1c9d-c6e4-512623474741; DEV0=MIG-def14cbb-599b-58f4-9cef-4befe9ff8506; DEV1=MIG-b35fcf93-7118-5556-80c8-9d7e3da575a3
free_mib() { nvidia-smi -i 1 2>/dev/null | awk -v gi="$1" '$1=="|" && $2=="1" && $3==gi && $5 ~ /^[01]$/ && $7 ~ /MiB$/ {u=$7; t=$9; gsub("MiB","",u); gsub("MiB","",t); print t-u; exit}'; }
free_dev() { case $1 in
  $GPU0) nvidia-smi -i 0 --query-gpu=memory.total,memory.used --format=csv,noheader,nounits | awk -F', ' '{print $1-$2}' ;;
  $DEV0) free_mib 1 ;; $DEV1) free_mib 2 ;; esac; }
add_job() { [ -f $L/$1.done ] || [ -f $Q/$1.claimed ] || echo "$1 $2" > $Q/$1.job; }
pop_job() { exec 9>$Q/.lock; flock 9; local f
  for f in $(ls $Q/*.job 2>/dev/null); do mv "$f" "${f%.job}.claimed"; cat "${f%.job}.claimed"; break; done; flock -u 9; }
worker() { local dev=$1 port=$2 job name seed st tries
  while :; do
    [ -f $D/jobs/STOP ] && return 0
    if [ -z "$(ls $Q/*.job 2>/dev/null)" ]; then
      [ -z "$(ls $Q/*.claimed 2>/dev/null)" ] && return 0; sleep 120; continue; fi
    [ "$(free_dev $dev)" -ge $NEED ] 2>/dev/null || { sleep 120; continue; }
    job=$(pop_job); [ -z "$job" ] && { sleep 60; continue; }
    read -r name seed <<< "$job"
    log "start $name on $dev port $port (free $(free_dev $dev) MiB)"
    ( cd $D && export CUDA_VISIBLE_DEVICES=$dev PRL_LMSTUDIO_URL=http://127.0.0.1:$port
      echo "==== $(date '+%F %T') job=$name dev=$dev llama=$(cat /scratch/inesh/llama.cpp/COMMIT) code=$(cat CODE_SHA256) $(grep -E 'max_completion_tokens|max_infer_s' prereg2/study.yaml | tr -s ' ')"
      $PY -c 'import sys; from prl.cli import main; sys.exit(main())' --lean-workers 6 run \
        --study $name --split main --models qwen3.5-4b --conditions Cn,Cf,Pn,Pf --seeds $seed --run-workers $W --allow-unfrozen
      st=$?; lms unload --all || true; exit $st ) >> $L/$name.log 2>&1
    st=$?
    if [ $st = 0 ]; then touch $L/$name.done; rm -f $Q/$name.claimed; log "done $name"
    else tries=$(( $(cat $L/$name.tries 2>/dev/null || echo 0) + 1 )); echo $tries > $L/$name.tries
      if [ $tries -lt 20 ]; then mv $Q/$name.claimed $Q/$name.job; log "$name exit $st on $dev, requeued (try $tries)"
      else rm -f $Q/$name.claimed; log "$name FAILED 20 times"; fi
      sleep 300; fi
  done; }
log "pipeline start; code $(cat $D/CODE_SHA256)"
add_job s2tok-4b-s11 11; add_job s2tok-4b-s23 23; add_job s2tok-4b-s37 37
worker $GPU0 1341 & sleep 30; worker $DEV1 1342 & sleep 30; worker $DEV0 1343 &
wait
for s in 11 23 37; do [ -f $L/s2tok-4b-s$s.done ] || { log "not all jobs done, not analysing"; exit 1; }; done
S=s2tok-4b-s11,s2tok-4b-s23,s2tok-4b-s37
( cd $D && $PY scripts/reverify.py --studies $S --threads 16 --out results/reverify_study2_tokcap \
  && $PY scripts/reverify.py --summary --out results/reverify_study2_tokcap ) >> $L/after.log 2>&1 \
  || { log "reverify FAILED"; exit 1; }
log "reverified"
( cd $D && $PY scripts/study2_analysis.py --study runs/s2tok-4b-s11,runs/s2tok-4b-s23,runs/s2tok-4b-s37 \
  --name study2_tokcap --models qwen3.5-4b --no-tex ) >> $L/after.log 2>&1 || { log "analysis FAILED"; exit 1; }
log "S2TOK_DONE"
