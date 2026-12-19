#!/bin/bash
# One extra worker for lane_seeds.sh's queue on a chosen device (used when a slice has room for a second job).
# Takes one queued job (by name), runs it exactly as lane_seeds.sh does, retries up to 20 times.
# Usage: extra_worker.sh DEVICE_UUID PORT JOBNAME
export PYTHONDONTWRITEBYTECODE=1
set -uo pipefail
DEV=$1; PORT=$2; NAME=$3
S3=/scratch/inesh/pig_vb/code; L=$S3/jobs/logs; Q=$S3/jobs/queue_seeds
log() { echo "$(date '+%F %T') $*" | tee -a $L/lane_seeds.log; }
exec 9>$Q/.lock; flock 9; [ -f $Q/$NAME.job ] || { flock -u 9; log "extra: $NAME not queued"; exit 1; }
mv $Q/$NAME.job $Q/$NAME.claimed; flock -u 9
read -r name model seed < $Q/$NAME.claimed
for t in $(seq 1 20); do
  log "start $name on $DEV port $PORT (extra worker, try $t)"
  SLICE=$DEV $S3/jobs/run_job3_slice.sh $name $PORT -- --study $name --split main --models $model \
    --conditions Cn,Cf,Pn,Pf --seeds $seed --run-workers 8 >> $L/$name.log 2>&1
  if tail -1 $L/$name.log | grep -q "exit=0"; then touch $L/$name.done; rm -f $Q/$name.claimed; log "done $name"; exit 0; fi
  log "$name failed on $DEV (extra worker, try $t), retrying"; sleep 300
done
mv $Q/$name.claimed $Q/$name.job; log "$name FAILED 20 times on extra worker, requeued"
