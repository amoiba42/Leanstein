#!/bin/bash
# Study 3, post-hoc dense mid-size arm (prereg3/deviations.md, 2026-12-14): Qwen3.5-9B on the main split, Cn/Cf/Pn/Pf.
#   lane_9b.sh a       seeds 11 and 37 on GPU 1 MIG device 0, study folder s3-main-9b-a, port 1273
#   lane_9b.sh b       seed 23 on GPU 1 MIG device 1, study folder s3-main-9b-b, port 1274
#   lane_9b.sh finish  waits for both lanes, re-verifies, analyses (infrastructure failures are re-run by hand)
# Logs to jobs/logs/pipeline_9b.log. Re-running a lane resumes it.
set -uo pipefail
S3=/scratch/inesh/pig_vb/code; L=$S3/jobs/logs
PY=/scratch/inesh/Leanstein/.venv/bin/python
. /scratch/inesh/irel_jobs/env.sh
export PRL_PREREG=prereg3
cd $S3
log() { echo "$(date '+%F %T') $*" | tee -a $L/pipeline_9b.log; }
DEV0=MIG-def14cbb-599b-58f4-9cef-4befe9ff8506   # GPU 1, MIG device 0
DEV1=MIG-b35fcf93-7118-5556-80c8-9d7e3da575a3   # GPU 1, MIG device 1
W="--run-workers ${W9:-12}"
lane() {  # name slice port seeds
  log "start $1 on $2 (seeds $4)"
  SLICE=$2 $S3/jobs/run_job3_slice.sh $1 $3 -- --study ${1//_/-} --split main --models qwen3.5-9b \
    --conditions Cn,Cf,Pn,Pf --seeds $4 $W >> $L/$1.log 2>&1
  tail -1 $L/$1.log | grep -q "exit=0" || { log "$1 FAILED"; exit 1; }
  touch $L/$1.done; log "done $1"
}
case "${1:-}" in
  a) lane s3_main_9b_a $DEV0 1273 11,37 ;;
  b) lane s3_main_9b_b $DEV1 1274 23 ;;
  finish)
    until [ -f $L/s3_main_9b_a.done ] && [ -f $L/s3_main_9b_b.done ]; do sleep 300; done
    KINDS=$(tail -1 $L/pool.log)
    $PY scripts/reverify.py --studies s3-main-9b-a,s3-main-9b-b --threads 16 --out results/reverify_study3_9b >> $L/reverify_9b.log 2>&1 \
      && $PY scripts/reverify.py --summary --out results/reverify_study3_9b >> $L/reverify_9b.log 2>&1 \
      || { log "reverify FAILED"; exit 1; }
    log "done reverify"
    $PY scripts/study2_analysis.py --study runs/s3-main-9b-a,runs/s3-main-9b-b --name study3_9b --kinds $KINDS \
      --models qwen3.5-9b --no-tex >> $L/analysis_9b.log 2>&1 || { log "analysis FAILED"; exit 1; }
    log "NINEB_DONE" ;;
  *) echo "usage: lane_9b.sh a|b|finish"; exit 2 ;;
esac
