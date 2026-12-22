#!/bin/bash
# Extra worker for the completion-cap re-run: takes queued jobs from pipeline.sh's queue (same lock, same .done
# markers) on the given device and port, so pipeline.sh's own analysis step still runs once all three seeds are done.
#   cd /data/inesh_s2tok && DEV=<uuid> PORT=1344 setsid nohup jobs/extra.sh > jobs/logs/extra.out 2>&1 < /dev/null &
export PYTHONDONTWRITEBYTECODE=1
set -uo pipefail
D=/data/inesh_s2tok; L=$D/jobs/logs; Q=$D/jobs/queue; W=8; DEV=${DEV:?}; PORT=${PORT:?}
PY=/scratch/inesh/Leanstein/.venv/bin/python
. /scratch/inesh/irel_jobs/env.sh
export PRL_PREREG=prereg2
log() { echo "$(date '+%F %T') $*" | tee -a $L/lane.log; }
pop_job() { exec 9>$Q/.lock; flock 9; local f
  for f in $(ls $Q/*.job 2>/dev/null); do mv "$f" "${f%.job}.claimed"; cat "${f%.job}.claimed"; break; done; flock -u 9; }
while :; do
  [ -f $D/jobs/STOP ] && exit 0
  job=$(pop_job); [ -z "$job" ] && { log "extra worker: queue empty, exiting"; exit 0; }
  read -r name seed <<< "$job"
  log "start $name on $DEV port $PORT (extra worker)"
  ( cd $D && export CUDA_VISIBLE_DEVICES=$DEV PRL_LMSTUDIO_URL=http://127.0.0.1:$PORT
    echo "==== $(date '+%F %T') job=$name dev=$DEV llama=$(cat /scratch/inesh/llama.cpp/COMMIT) code=$(cat CODE_SHA256) $(grep -E 'max_completion_tokens|max_infer_s' prereg2/study.yaml | tr -s ' ')"
    $PY -c 'import sys; from prl.cli import main; sys.exit(main())' --lean-workers 6 run \
      --study $name --split main --models qwen3.5-4b --conditions Cn,Cf,Pn,Pf --seeds $seed --run-workers $W --allow-unfrozen
    st=$?; lms unload --all || true; exit $st ) >> $L/$name.log 2>&1
  st=$?
  if [ $st = 0 ]; then touch $L/$name.done; rm -f $Q/$name.claimed; log "done $name"
  else tries=$(( $(cat $L/$name.tries 2>/dev/null || echo 0) + 1 )); echo $tries > $L/$name.tries
    if [ $tries -lt 20 ]; then mv $Q/$name.claimed $Q/$name.job; log "$name exit $st on $DEV, requeued (try $tries)"
    else rm -f $Q/$name.claimed; log "$name FAILED 20 times"; fi
    sleep 300; fi
done
