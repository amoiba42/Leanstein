#!/bin/bash
# Study 3 larger-model arm (prereg3): once study 3 is frozen and the 35B download is verified, waits until GPU 0 or
# one of GPU 1's two 2g.48gb MIG slices has NEED_MIB free (other jobs share them; GPU 0 preferred), runs Qwen3.5-35B-A3B there on the
# main split (seed 11, Cn/Cf/Pn/Pf), then re-verifies its successes and analyses it. Port 1272, own study folder.
# Logs to jobs/logs/pipeline_large.log. The model needs about 23 GB of the slice's 48 GB.
set -uo pipefail
S3=/scratch/inesh/pig_vb/code; L=$S3/jobs/logs
PY=/scratch/inesh/Leanstein/.venv/bin/python
. /scratch/inesh/irel_jobs/env.sh
export PRL_PREREG=prereg3
cd $S3
log() { echo "$(date '+%F %T') $*" | tee -a $L/pipeline_large.log; }
NEED_MIB=${NEED_MIB:-25000}
DEV0=MIG-def14cbb-599b-58f4-9cef-4befe9ff8506   # GPU 1, GPU instance 1 (MIG device 0)
DEV1=MIG-b35fcf93-7118-5556-80c8-9d7e3da575a3   # GPU 1, GPU instance 2 (MIG device 1)
GPU0=GPU-decb84a6-1ebf-1c9d-c6e4-512623474741   # GPU 0, whole card (96 GB, shared with other users)
# free MiB on GPU 1's MIG device with GPU-instance id $1, from the MIG table of nvidia-smi
free_mib() { nvidia-smi -i 1 2>/dev/null | awk -v gi="$1" '$1=="|" && $2=="1" && $3==gi && $5 ~ /^[01]$/ && $7 ~ /MiB$/ {u=$7; t=$9; gsub("MiB","",u); gsub("MiB","",t); print t-u; exit}'; }
log "waiting for the prereg3 freeze and the 35B download"
until [ -f prereg3/FREEZE.json ] && grep -q DL_DONE /scratch/inesh/pig_vb/dl_35b.log 2>/dev/null; do
  grep -q DL_FAILED /scratch/inesh/pig_vb/dl_35b.log 2>/dev/null && { log "download FAILED"; exit 1; }
  sleep 300; done
free_gpu0() { nvidia-smi -i 0 --query-gpu=memory.total,memory.used --format=csv,noheader,nounits 2>/dev/null | awk -F', ' '{print $1-$2}'; }
log "waiting for ${NEED_MIB} MiB free (now gpu0 $(free_gpu0) MiB, dev0 $(free_mib 1) MiB, dev1 $(free_mib 2) MiB)"
SLICE=""
until [ -n "$SLICE" ]; do
  g0=$(free_gpu0); f0=$(free_mib 1); f1=$(free_mib 2)
  if [ "${g0:-0}" -ge "$NEED_MIB" ]; then SLICE=$GPU0
  elif [ "${f1:-0}" -ge "$NEED_MIB" ] && [ "${f1:-0}" -ge "${f0:-0}" ]; then SLICE=$DEV1
  elif [ "${f0:-0}" -ge "$NEED_MIB" ]; then SLICE=$DEV0
  elif [ "${f1:-0}" -ge "$NEED_MIB" ]; then SLICE=$DEV1
  else sleep 300; fi
done
KINDS=$(tail -1 $L/pool.log)
log "start s3_main_35b on $SLICE (free gpu0 $g0 MiB, dev0 $f0 MiB, dev1 $f1 MiB; kinds $KINDS)"
SLICE=$SLICE $S3/jobs/run_job3_slice.sh s3_main_35b 1272 -- --study s3-main-35b --split main --models qwen3.5-35b-a3b \
  --conditions Cn,Cf,Pn,Pf --seeds 11 --run-workers ${W35:-8} >> $L/s3_main_35b.log 2>&1
tail -1 $L/s3_main_35b.log | grep -q "exit=0" || { log "s3_main_35b FAILED"; exit 1; }
touch $L/s3_main_35b.done; log "done s3_main_35b"
$PY scripts/reverify.py --studies s3-main-35b --threads 16 --out results/reverify_study3_large >> $L/reverify_large.log 2>&1 \
  && $PY scripts/reverify.py --summary --out results/reverify_study3_large >> $L/reverify_large.log 2>&1 \
  || { log "reverify FAILED"; exit 1; }
log "done reverify"
$PY scripts/study2_analysis.py --study runs/s3-main-35b --name study3_large --kinds $KINDS --models qwen3.5-35b-a3b \
  --no-tex >> $L/analysis_large.log 2>&1 || { log "analysis FAILED"; exit 1; }
log "LARGE_DONE"
