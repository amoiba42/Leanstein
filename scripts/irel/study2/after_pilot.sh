#!/bin/bash
# Study 2, unattended on IREL (run in tmux): waits for both pilot lanes, then
#   power note -> pilot summary -> freeze prereg2 -> main lanes A and B -> re-verify every success -> analysis.
# Every step logs to jobs/logs/pipeline.log. A failed step stops the pipeline (nothing later runs).
# jobs/STOP stops the lanes before their next job (lanes2.sh).
set -uo pipefail
S2=/scratch/inesh/pig_study2; L=$S2/jobs/logs
PY=/scratch/inesh/Leanstein/.venv/bin/python
. /scratch/inesh/irel_jobs/env.sh
export PRL_PREREG=prereg2
cd $S2
log() { echo "$(date '+%F %T') $*" | tee -a $L/pipeline.log; }
step() { local name=$1; shift; log "start $name"; if "$@" >> $L/$name.log 2>&1; then log "done $name"; else log "FAILED $name (see $L/$name.log), pipeline stopped"; exit 1; fi; }
waitdone() { while true; do
  local all=1; for j in "$@"; do [ -f $L/$j.done ] || all=0; done
  [ $all = 1 ] && return 0
  grep -q FAILED $L/lane_*.out 2>/dev/null && { log "a lane FAILED, pipeline stopped"; exit 1; }
  sleep 120; done; }

log "pipeline started; waiting for the pilot"
waitdone s2_pilot_2b s2_pilot_4b
step power $PY scripts/study2_power.py --pilot runs/s2-pilot-2b,runs/s2-pilot-4b --study1 /scratch/inesh/Leanstein/runs/main
step pilot_summary $PY scripts/study2_analysis.py --study runs/s2-pilot-2b,runs/s2-pilot-4b --split pilot --tag pilot
step freeze $PY -c 'import sys; from prl.cli import main; sys.exit(main())' freeze --note "study 2 freeze after pilot and power note (code $(cat CODE_SHA256))"
log "freeze: $(grep -o '"digest": "[0-9a-f]*"' prereg2/FREEZE.json)"
tmux new-session -d -s s2_main_A "$S2/jobs/lanes2.sh main-A >> $L/lane_main_A.out 2>&1"
tmux new-session -d -s s2_main_B "$S2/jobs/lanes2.sh main-B >> $L/lane_main_B.out 2>&1"
log "main lanes A and B started"
waitdone s2_main_2b s2_main_gemma s2_main_4b
step reverify $PY scripts/reverify.py --studies s2-main-2b,s2-main-4b,s2-main-gemma --threads 16 --out results/reverify_study2
step reverify_summary $PY scripts/reverify.py --summary --out results/reverify_study2
step analysis $PY scripts/study2_analysis.py --study runs/s2-main-2b,runs/s2-main-4b,runs/s2-main-gemma
log "PIPELINE_DONE"
