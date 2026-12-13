#!/bin/bash
# Study 3: re-run the one run that ended in an infrastructure error (s3-main-2b, 2026-12-11 14:32, a verify-cache
# rename race; prereg3/analysis_plan.md: "Infrastructure errors are re-run"). The driver resumes, so only the missing
# run executes. Then repeats the pipeline's tail unchanged: re-verify, analysis, precision arm, and the paper macros.
set -uo pipefail
S3=/scratch/inesh/pig_vb/code; L=$S3/jobs/logs; T=/scratch/inesh/pig_vb/tools
PY=/scratch/inesh/Leanstein/.venv/bin/python
. /scratch/inesh/irel_jobs/env.sh
export PRL_PREREG=prereg3
cd $S3
log() { echo "$(date '+%F %T') $*" | tee -a $L/rerun_infra.log; }
step() { local n=$1; shift; log "start $n"; "$@" >> $L/rerun_infra_$n.log 2>&1 || { log "$n FAILED"; exit 1; }; log "done $n"; }
KINDS=$(tail -1 $L/pool.log)
log "rerun s3_main_2b (resume)"
$S3/jobs/run_job3.sh s3_main_2b 1270 -- --study s3-main-2b --split main --models qwen3.5-2b \
  --conditions C,BP,Cn,Cf,Pn,Pf --run-workers 12 >> $L/s3_main_2b.log 2>&1
tail -1 $L/s3_main_2b.log | grep -q "exit=0" || { log "rerun FAILED"; exit 1; }
log "runs.jsonl lines: $(wc -l < runs/s3-main-2b/runs.jsonl)"
step reverify $PY scripts/reverify.py --studies s3-main-2b,s3-main-4b,s3-main-4b-q8 --threads 16 --out results/reverify_study3
step reverify_summary $PY scripts/reverify.py --summary --out results/reverify_study3
step analysis $PY scripts/study2_analysis.py --study runs/s3-main-2b,runs/s3-main-4b --name study3 --kinds $KINDS --no-tex
step precision $PY scripts/veribench/precision_arm.py --q4 runs/s3-main-4b --q8 runs/s3-main-4b-q8 --kinds $KINDS
(cd $T && PYTHONPATH=$S3 $PY scripts/veribench/paper_tex.py --root $S3 --out $T/study3_results.tex > $T/paper_tex.log 2>&1) \
  || { log "paper_tex FAILED"; exit 1; }
log "RERUN_DONE"
