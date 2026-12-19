#!/bin/bash
# Model-free mutation-repair baseline on IREL (exploratory, added after review). Runs scripts/mutation_baseline.py
# in /scratch/inesh/pig_mub/<name> (a copy of the study's prl, identical to the frozen folder, with its data linked
# read-only), retrying up to 10 times; the script resumes from its CSV. Usage: run_mub.sh verina|vb
export PYTHONDONTWRITEBYTECODE=1
set -uo pipefail
NAME=$1; case $NAME in verina) PR=prereg2 ;; vb) PR=prereg3 ;; *) exit 2 ;; esac
D=/scratch/inesh/pig_mub/$NAME; cd $D; . /scratch/inesh/irel_jobs/env.sh; export PRL_PREREG=$PR
log() { echo "$(date '+%F %T') $*" >> /scratch/inesh/pig_mub/mub.log; }
log "start $NAME"
for t in $(seq 1 10); do
  /scratch/inesh/Leanstein/.venv/bin/python scripts/mutation_baseline.py --split main --kinds mutant,natural \
    --out results/mutation_baseline --workers 8 >> $D/mub.log 2>&1 && { log "MUB_DONE $NAME"; exit 0; }
  log "$NAME failed (try $t), retrying"; sleep 120
done
log "MUB_FAILED $NAME"
