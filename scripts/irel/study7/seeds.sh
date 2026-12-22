#!/bin/bash
# Study 7 added seeds 23 and 37 (prereg7/deviations.md, 2026-12-22): same as pipeline7.sh but seeds 23/37. Detached:
#   cd /data/inesh_pig7 && setsid nohup code/jobs/seeds.sh > seeds.out 2>&1 < /dev/null &
# Uses the study 7 server launcher (/data/inesh_pig7/bin/lms: '-think' keys with a 3,072-token reasoning budget).
export PYTHONDONTWRITEBYTECODE=1
set -uo pipefail
R=/data/inesh_pig7; D=$R/code; L=$R/logs; Q=$R/queue
PY=/scratch/inesh/Leanstein/.venv/bin/python
PRL() { $PY -c 'import sys; from prl.cli import main; sys.exit(main())' "$@"; }
. /scratch/inesh/irel_jobs/env.sh
export PATH=$R/bin:$PATH PRL_PREREG=prereg7
mkdir -p $L $Q
log() { echo "$(date '+%F %T') $*" | tee -a $L/seeds.log; }
declare -A NEED=([qwen3.5-4b-think]=10000 [qwen3.5-9b-think]=14000)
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
worker() { local dev=$1 port=$2 job name model st tries
  while :; do
    if [ -z "$(ls $Q/*.job 2>/dev/null)" ]; then
      [ -z "$(ls $Q/*.claimed 2>/dev/null)" ] && return 0; sleep 120; continue; fi
    [ -f $R/STOP ] && return 0
    job=$(pop_job_fitting "$(free_dev $dev)"); [ -z "$job" ] && { sleep 120; continue; }
    read -r name model seed <<< "$job"
    log "start $name on $dev port $port (free $(free_dev $dev) MiB)"
    ( cd $D && export CUDA_VISIBLE_DEVICES=$dev PRL_LMSTUDIO_URL=http://127.0.0.1:$port
      echo "==== $(date '+%F %T') job=$name dev=$dev llama=$(cat /scratch/inesh/llama.cpp/COMMIT) code=$(cat CODE_SHA256)"
      PRL --lean-workers 6 run --study $name --split main --kinds mutant,natural --models $model \
        --conditions Cf,Pf,K --seeds $seed --families "$(paste -sd, prereg7/subset.txt)" --run-workers 8; st=$?
      lms unload --all || true; exit $st ) >> $L/$name.log 2>&1
    st=$?
    if [ $st = 0 ]; then touch $L/$name.done; rm -f $Q/$name.claimed; log "done $name"
    else tries=$(( $(cat $L/$name.tries 2>/dev/null || echo 0) + 1 )); echo $tries > $L/$name.tries
      if [ $tries -lt 20 ]; then mv $Q/$name.claimed $Q/$name.job; log "$name exit $st on $dev, requeued (try $tries)"
      else rm -f $Q/$name.claimed; log "$name FAILED 20 times"; fi
      sleep 300; fi
  done; }
log "seeds start; code $(cat $D/CODE_SHA256); freeze $(cd $D && $PY -c 'from prl.prereg import freeze_status; print(freeze_status())')"
for s in 23 37; do add_job s7-4b-s$s qwen3.5-4b-think $s; add_job s7-9b-s$s qwen3.5-9b-think $s; done
worker $GPU0 1325 & sleep 30; worker $DEV1 1326 & sleep 30; worker $DEV0 1327 &
wait
for j in s7-4b-s23 s7-4b-s37 s7-9b-s23 s7-9b-s37; do [ -f $L/$j.done ] || { log "seeds: not all jobs done"; exit 1; }; done
( cd $R/rv && $PY scripts/reverify.py --studies s7-4b-s23,s7-4b-s37,s7-9b-s23,s7-9b-s37 --threads 16 --out results/reverify_study7_seeds \
  && $PY scripts/reverify.py --summary --out results/reverify_study7_seeds ) >> $L/reverify_seeds.log 2>&1 \
  && log "seeds: reverified" || { log "seeds: reverify FAILED"; exit 1; }
log "S7SEEDS_DONE"
