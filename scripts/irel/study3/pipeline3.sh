#!/bin/bash
# Study 3 (VeriBench), unattended on IREL (run in tmux from /scratch/inesh/pig_vb/code):
#   wait for natural bugs -> splits -> pool rule -> pilot lanes -> power note -> pilot summary -> freeze prereg3
#   -> main lanes A and B -> re-verify every success -> analysis.
# Each step logs to jobs/logs/pipeline.log; a failed step stops the pipeline. jobs/STOP stops the lanes.
set -uo pipefail
S3=/scratch/inesh/pig_vb/code; L=$S3/jobs/logs; mkdir -p $L
PY=/scratch/inesh/Leanstein/.venv/bin/python
. /scratch/inesh/irel_jobs/env.sh
export PRL_PREREG=prereg3
cd $S3
log() { echo "$(date '+%F %T') $*" | tee -a $L/pipeline.log; }
step() { local name=$1; shift; log "start $name"; if "$@" >> $L/$name.log 2>&1; then log "done $name"; else log "FAILED $name (see $L/$name.log), pipeline stopped"; exit 1; fi; }
waitdone() { while true; do
  local all=1; for j in "$@"; do [ -f $L/$j.done ] || all=0; done
  [ $all = 1 ] && return 0
  grep -q FAILED $L/lane_*.out 2>/dev/null && { log "a lane FAILED, pipeline stopped"; exit 1; }
  sleep 120; done; }

log "pipeline started; waiting for natural bugs"
until grep -q "NATURAL_DONE\|NATURAL_FAILED" /scratch/inesh/pig_vb/natural.log; do sleep 60; done
grep -q NATURAL_FAILED /scratch/inesh/pig_vb/natural.log && { log "natural bugs FAILED, pipeline stopped"; exit 1; }
find prl scripts -name '*.py' | sort | xargs sha256sum | sha256sum | cut -c1-16 > CODE_SHA256
log "code $(cat CODE_SHA256)"
step splits $PY scripts/veribench/make_splits.py
step pool $PY scripts/veribench/pool_decision.py
NMAIN=$(tail -2 $L/pool.log | head -1); KINDS=$(tail -1 $L/pool.log)
log "pool: kinds=$KINDS main families=$NMAIN"
tmux new-session -d -s s3_pilot_2b "$S3/jobs/lanes3.sh pilot-2b >> $L/lane_pilot_2b.out 2>&1"
tmux new-session -d -s s3_pilot_4b "$S3/jobs/lanes3.sh pilot-4b >> $L/lane_pilot_4b.out 2>&1"
waitdone s3_pilot_2b s3_pilot_4b
step power $PY scripts/study2_power.py --pilot runs/s3-pilot-2b,runs/s3-pilot-4b --n-main $NMAIN --kinds $KINDS --name study3
step pilot_summary $PY scripts/study2_analysis.py --study runs/s3-pilot-2b,runs/s3-pilot-4b --split pilot --tag pilot --name study3 --kinds $KINDS --no-tex
step freeze $PY -c 'import sys; from prl.cli import main; sys.exit(main())' freeze --note "study 3 freeze after pilot and power note (code $(cat CODE_SHA256))"
log "freeze: $(grep -o '"digest": "[0-9a-f]*"' prereg3/FREEZE.json)"
tmux new-session -d -s s3_main_A "$S3/jobs/lanes3.sh main-A >> $L/lane_main_A.out 2>&1"
tmux new-session -d -s s3_main_B "$S3/jobs/lanes3.sh main-B >> $L/lane_main_B.out 2>&1"
log "main lanes A and B started"
waitdone s3_main_2b s3_main_4b_q8 s3_main_4b
step reverify $PY scripts/reverify.py --studies s3-main-2b,s3-main-4b,s3-main-4b-q8 --threads 16 --out results/reverify_study3
step reverify_summary $PY scripts/reverify.py --summary --out results/reverify_study3
step analysis $PY scripts/study2_analysis.py --study runs/s3-main-2b,runs/s3-main-4b --name study3 --kinds $KINDS --no-tex
step precision $PY scripts/veribench/precision_arm.py --q4 runs/s3-main-4b --q8 runs/s3-main-4b-q8 --kinds $KINDS
log "PIPELINE_DONE"
