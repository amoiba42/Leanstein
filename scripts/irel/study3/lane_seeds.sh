#!/bin/bash
# Post-hoc (prereg3/deviations.md, 2026-12-18): seeds 23 and 37 for study 3's 8-bit and 35B arms, cells Cn/Cf/Pn/Pf,
# main split, in the frozen study 3 folder. One worker per allowed device takes the next queued job that fits in the
# device's free memory; a failed job is requeued (at most 20 tries). Then re-verifies the new runs. Detached:
#   cd /scratch/inesh/pig_vb/code && setsid nohup jobs/lane_seeds.sh > jobs/logs/lane_seeds.out 2>&1 < /dev/null &
export PYTHONDONTWRITEBYTECODE=1
set -uo pipefail
S3=/scratch/inesh/pig_vb/code; L=$S3/jobs/logs; Q=$S3/jobs/queue_seeds
PY=/scratch/inesh/Leanstein/.venv/bin/python
. /scratch/inesh/irel_jobs/env.sh
export PRL_PREREG=prereg3
cd $S3; mkdir -p $Q
log() { echo "$(date '+%F %T') $*" | tee -a $L/lane_seeds.log; }
declare -A NEED=([qwen3.5-4b-q8]=11000 [qwen3.5-35b-a3b]=26000)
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
    if [ -z "$(ls $Q/*.job 2>/dev/null)" ]; then [ -z "$(ls $Q/*.claimed 2>/dev/null)" ] && return 0; sleep 120; continue; fi
    [ -f $S3/jobs/STOP ] && return 0
    job=$(pop_job_fitting "$(free_dev $dev)"); [ -z "$job" ] && { sleep 180; continue; }
    read -r name model seed <<< "$job"
    log "start $name on $dev port $port (free $(free_dev $dev) MiB)"
    SLICE=$dev $S3/jobs/run_job3_slice.sh $name $port -- --study $name --split main --models $model \
      --conditions Cn,Cf,Pn,Pf --seeds $seed --run-workers 8 >> $L/$name.log 2>&1
    if tail -1 $L/$name.log | grep -q "exit=0"; then touch $L/$name.done; rm -f $Q/$name.claimed; log "done $name"
    else tries=$(( $(cat $L/$name.tries 2>/dev/null || echo 0) + 1 )); echo $tries > $L/$name.tries
      if [ $tries -lt 20 ]; then mv $Q/$name.claimed $Q/$name.job; log "$name failed on $dev, requeued (try $tries)"
      else rm -f $Q/$name.claimed; log "$name FAILED 20 times"; fi
      sleep 300; fi
  done; }
log "lane_seeds start; code $(cat CODE_SHA256); prereg3 freeze $($PY -c 'from prl.prereg import freeze_status; print(freeze_status()[0])')"
add_job s3-main-4b-q8-s23 qwen3.5-4b-q8 23; add_job s3-main-4b-q8-s37 qwen3.5-4b-q8 37
add_job s3-main-35b-s23 qwen3.5-35b-a3b 23; add_job s3-main-35b-s37 qwen3.5-35b-a3b 37
worker $GPU0 1280 & worker $DEV1 1282 & worker $DEV0 1281 &
wait
n=$(ls $L/s3-main-*-s23.done $L/s3-main-*-s37.done 2>/dev/null | wc -l)
if [ $n -ge 4 ]; then
  $PY scripts/reverify.py --studies s3-main-4b-q8-s23,s3-main-4b-q8-s37,s3-main-35b-s23,s3-main-35b-s37 --threads 16 \
    --out results/reverify_study3_seeds >> $L/reverify_seeds.log 2>&1 \
    && $PY scripts/reverify.py --summary --out results/reverify_study3_seeds >> $L/reverify_seeds.log 2>&1 && log "done reverify"
fi
log "SEEDS_DONE"
