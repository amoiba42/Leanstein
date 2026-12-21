#!/bin/bash
# Study 6 pipeline (prereg6/analysis_plan.md). Detached, from /data/inesh_pig6:
#   setsid nohup vb/jobs/pipeline6.sh > pipeline6.out 2>&1 < /dev/null &
# Phase 1: natural bugs from the four generators on each benchmark's main families (both benchmarks in parallel).
# Phase 2: apply the splits and draw one natural instance per family (analysis/select_natural.py).
# Phase 3: one job per (benchmark, model, seed) running Cn, Cf, Pn, Pf and K together. One worker per allowed device
#          takes the next queued job whose model fits in the device's free memory; a failed job is re-queued (at most
#          20 tries). Re-running resumes: finished phases and jobs are skipped.
# Phase 4: re-verification of every success, then prereg6/analysis/analyze.py.
export PYTHONDONTWRITEBYTECODE=1
set -uo pipefail
R=/data/inesh_pig6; L=$R/logs; Q=$R/queue
PY=/scratch/inesh/Leanstein/.venv/bin/python
PRL() { $PY -c 'import sys; from prl.cli import main; sys.exit(main())' "$@"; }
. /scratch/inesh/irel_jobs/env.sh
mkdir -p $L $Q
log() { echo "$(date '+%F %T') $*" | tee -a $L/pipeline6.log; }
declare -A DIR=([vb]=$R/vb [verina]=$R/verina)
declare -A PRE=([vb]=prereg6 [verina]=prereg6v)
declare -A W=([qwen3.5-2b]=8 [qwen3.5-4b]=8 [qwen3.5-9b]=8 [qwen3.5-4b-q8]=8 [qwen3.5-35b-a3b]=8)
declare -A NEED=([qwen3.5-2b]=6000 [qwen3.5-4b]=8000 [qwen3.5-9b]=12000 [qwen3.5-4b-q8]=10000 [qwen3.5-35b-a3b]=26000)
declare -A TAG=([qwen3.5-2b]=2b [qwen3.5-4b]=4b [qwen3.5-9b]=9b [qwen3.5-4b-q8]=4bq8 [qwen3.5-35b-a3b]=35b)
GPU0=GPU-decb84a6-1ebf-1c9d-c6e4-512623474741; DEV0=MIG-def14cbb-599b-58f4-9cef-4befe9ff8506; DEV1=MIG-b35fcf93-7118-5556-80c8-9d7e3da575a3
free_mib() { nvidia-smi -i 1 2>/dev/null | awk -v gi="$1" '$1=="|" && $2=="1" && $3==gi && $5 ~ /^[01]$/ && $7 ~ /MiB$/ {u=$7; t=$9; gsub("MiB","",u); gsub("MiB","",t); print t-u; exit}'; }
free_dev() { case $1 in
  $GPU0) nvidia-smi -i 0 --query-gpu=memory.total,memory.used --format=csv,noheader,nounits | awk -F', ' '{print $1-$2}' ;;
  $DEV0) free_mib 1 ;; $DEV1) free_mib 2 ;; esac; }
wait_mem() { while [ "$(free_dev $1)" -lt "$2" ] 2>/dev/null; do sleep 120; done; }

# a device with at least $1 MiB free, claimed under a lock so two collections never pick the same one
pick_dev() { local d; exec 8>$Q/.devlock; flock 8
  while :; do for d in $DEV0 $DEV1 $GPU0; do
      [ -f $Q/.busy-$d ] && continue
      if [ "$(free_dev $d)" -ge "$1" ] 2>/dev/null; then touch $Q/.busy-$d; flock -u 8; echo $d; return; fi
    done; sleep 120; done; }
collect() { local b=$1 port=$2 tries=0 dev
  [ -f $L/collect-$b.done ] && return 0
  while :; do
    dev=$(pick_dev 9000)
    log "collect $b on $dev (free $(free_dev $dev) MiB)"
    ( cd ${DIR[$b]} && export CUDA_VISIBLE_DEVICES=$dev PRL_LMSTUDIO_URL=http://127.0.0.1:$port PRL_PREREG=${PRE[$b]}
      ids=$($PY -c 'import json; print(",".join(json.load(open("data/splits.json"))["main"]))')
      echo "==== $(date '+%F %T') collect $b dev=$dev llama=$(cat /scratch/inesh/llama.cpp/COMMIT) code=$(cat CODE_SHA256)"
      PRL --lean-workers 8 bugs natural --ids "$ids" --run-workers 8; st=$?
      PRL_LMSTUDIO_URL=http://127.0.0.1:$port lms unload --all || true; exit $st ) >> $L/collect-$b.log 2>&1
    st=$?; rm -f $Q/.busy-$dev
    if [ $st = 0 ]; then touch $L/collect-$b.done; log "collected $b"; return 0; fi
    tries=$((tries+1)); log "collect $b failed (try $tries)"; [ $tries -ge 20 ] && return 1; sleep 300
  done; }

select_bugs() { local b=$1
  [ -f $L/select-$b.done ] && return 0
  ( cd ${DIR[$b]} && export PRL_PREREG=${PRE[$b]}
    $PY -c 'import json; from prl.tasks import splits as SP; from prl.config import PATHS; print(SP.apply_splits(json.load(open(PATHS.data / "splits.json"))))'
    $PY ${PRE[$b]}/analysis/select_natural.py ) >> $L/select-$b.log 2>&1 && touch $L/select-$b.done && log "selected $b"; }

add_job() { [ -f $L/$1.done ] || [ -f $Q/$1.claimed ] || echo "$1 $2 $3 $4" > $Q/$1.job; }
pop_job_fitting() { exec 9>$Q/.lock; flock 9; local f m
  for f in $(ls $Q/*.job 2>/dev/null); do m=$(awk '{print $3}' "$f")
    if [ "$1" -ge "${NEED[$m]}" ] 2>/dev/null; then mv "$f" "${f%.job}.claimed"; cat "${f%.job}.claimed"; break; fi
  done; flock -u 9; }
worker() { local dev=$1 port=$2 job name b model seed st tries
  while :; do
    if [ -z "$(ls $Q/*.job 2>/dev/null)" ]; then
      [ -z "$(ls $Q/*.claimed 2>/dev/null)" ] && return 0; sleep 120; continue; fi
    [ -f $R/STOP ] && { log "STOP present, worker $dev exits"; return 0; }
    # the conditional 35B arm runs only if it starts by 2027-01-04 (prereg6/analysis_plan.md)
    if [ "$(date +%s)" -gt "$(date -d 2027-01-05 +%s)" ] && ls $Q/*35b*.job >/dev/null 2>&1; then
      exec 9>$Q/.lock; flock 9; for f in $Q/*35b*.job; do [ -f "$f" ] && mv "$f" "${f%.job}.dropped" && log "dropped $(basename $f) (deadline)"; done; flock -u 9; fi
    job=$(pop_job_fitting "$(free_dev $dev)"); [ -z "$job" ] && { sleep 120; continue; }
    read -r name b model seed <<< "$job"
    log "start $name on $dev port $port (free $(free_dev $dev) MiB)"
    ( cd ${DIR[$b]} && export CUDA_VISIBLE_DEVICES=$dev PRL_LMSTUDIO_URL=http://127.0.0.1:$port PRL_PREREG=${PRE[$b]}
      echo "==== $(date '+%F %T') job=$name dev=$dev llama=$(cat /scratch/inesh/llama.cpp/COMMIT) code=$(cat CODE_SHA256)"
      PRL --lean-workers 6 run --study ${name#*_} --split main --kinds natural --models $model \
        --conditions Cn,Cf,Pn,Pf,K --seeds $seed --run-workers ${W[$model]}; st=$?
      PRL_LMSTUDIO_URL=http://127.0.0.1:$port lms unload --all || true; exit $st ) >> $L/$name.log 2>&1
    st=$?
    if [ $st = 0 ]; then touch $L/$name.done; rm -f $Q/$name.claimed; log "done $name"
    else tries=$(( $(cat $L/$name.tries 2>/dev/null || echo 0) + 1 )); echo $tries > $L/$name.tries
      if [ $tries -lt 20 ]; then mv $Q/$name.claimed $Q/$name.job; log "$name exit $st on $dev, requeued (try $tries)"
      else rm -f $Q/$name.claimed; log "$name FAILED 20 times"; fi
      sleep 300; fi
  done; }

log "pipeline6 start; code vb $(cat $R/vb/CODE_SHA256) verina $(cat $R/verina/CODE_SHA256)"
for b in vb verina; do
  st=$(cd ${DIR[$b]} && PRL_PREREG=${PRE[$b]} $PY -c 'from prl.prereg import freeze_status; print(freeze_status())')
  log "$b ${PRE[$b]} freeze: $st"
done
rm -f $Q/.busy-*; collect vb 1314 & sleep 5; collect verina 1315 & wait
select_bugs vb; select_bugs verina
# queue: names sort in priority order (prefix), then (benchmark, model, seed)
n=0
for spec in "vb qwen3.5-4b-q8" "vb qwen3.5-2b" "verina qwen3.5-2b" "verina qwen3.5-4b" "vb qwen3.5-4b" "vb qwen3.5-9b" \
            "verina qwen3.5-9b" "vb qwen3.5-35b-a3b"; do
  read -r b m <<< "$spec"; n=$((n+1))
  for s in 11 23 37; do add_job "p$(printf %02d $n)_s6-$b-${TAG[$m]}-s$s" $b $m $s; done
done
worker $DEV1 1311 & worker $DEV0 1312 & worker $GPU0 1313 &
wait
log "start reverify"
# re-verification uses the research repo's reverify.py (phase-aware for K; prereg5/deviations.md), run from a copy of
# each code folder so that the run folders' code stays byte-identical
for b in vb verina; do
  RV=$R/rv_$b
  if [ ! -d $RV ]; then mkdir -p $RV && cp -a ${DIR[$b]}/{prl,scripts,pyproject.toml,data,cache,${PRE[$b]}} $RV/ \
     && ln -s /scratch/inesh/Leanstein/lean_env $RV/lean_env && ln -s ${DIR[$b]}/runs $RV/runs && cp $R/upload/reverify.py $RV/scripts/reverify.py; fi
  ( cd $RV && export PRL_PREREG=${PRE[$b]}
    $PY scripts/reverify.py --studies $(ls -d runs/s6-* | xargs -n1 basename | paste -sd,) --threads 16 --out results/reverify_study6 \
      && $PY scripts/reverify.py --summary --out results/reverify_study6 ) >> $L/reverify-$b.log 2>&1 && log "reverified $b"
done
( cd $R/vb && PRL_PREREG=prereg6 $PY prereg6/analysis/analyze.py --vb 'runs/s6-*' --verina-root $R/verina --verina 'runs/s6-*' ) \
  >> $L/analysis.log 2>&1 && log "done analysis"
log "S6_DONE"
