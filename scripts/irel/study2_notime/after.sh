#!/bin/bash
# After the no-time-cap re-run (prereg2/deviations.md, 2026-12-18): waits for both extra lanes' success markers,
# then re-verifies every success and runs the study 2 analysis on the re-run (exploratory). Detached:
#   cd /scratch/inesh/pig_s2nt && setsid nohup jobs/after.sh > jobs/logs/after.out 2>&1 < /dev/null &
export PYTHONDONTWRITEBYTECODE=1
set -uo pipefail
D=/scratch/inesh/pig_s2nt; L=$D/jobs/logs; PY=/scratch/inesh/Leanstein/.venv/bin/python
. /scratch/inesh/irel_jobs/env.sh; export PRL_PREREG=prereg2; cd $D
log() { echo "$(date '+%F %T') $*" >> $L/lane.log; }
until [ -f $L/s2nt-4b-s37.xdone ] && [ -f $L/s2nt-gemma-s11.xdone ]; do
  grep -q "FAILED" $L/lane.log && { log "after: a job FAILED, not analysing"; exit 1; }; sleep 300; done
S=runs/s2nt-4b-s11,runs/s2nt-4b-s23,runs/s2nt-4b-s37,runs/s2nt-gemma-s11
$PY scripts/reverify.py --studies s2nt-4b-s11,s2nt-4b-s23,s2nt-4b-s37,s2nt-gemma-s11 --threads 16 \
  --out results/reverify_study2_notime >> $L/after.log 2>&1 \
  && $PY scripts/reverify.py --summary --out results/reverify_study2_notime >> $L/after.log 2>&1 \
  || { log "after: reverify FAILED"; exit 1; }
log "after: done reverify"
$PY scripts/study2_analysis.py --study $S --name study2_notime --models qwen3.5-4b,gemma-4-e4b-it --no-tex \
  >> $L/after.log 2>&1 || { log "after: analysis FAILED"; exit 1; }
log "S2NT_DONE"
