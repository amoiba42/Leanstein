#!/bin/bash
# Study 4 supervisor: keeps every study 4 job going until the pipeline logs S4_DONE. Every 2 minutes:
# 1. a job that pipeline4.sh gave up on (*.failed, three failed tries; on this shared machine almost always a model
#    that could not load because other users' jobs held the memory) goes back into the queue;
# 2. while jobs wait, the extra worker on MIG device 0 (extra_worker4.sh) runs;
# 3. if pipeline4.sh is not running, has not logged S4_DONE, and no job is running (no *.claimed, checked under the
#    queue lock so no job can be claimed meanwhile), it is restarted; it resumes (done jobs are skipped).
# A job is requeued at most 30 times and the pipeline restarted at most 20 times; beyond that it logs ATTENTION.
S4=/scratch/inesh/pig_s4/code; L=$S4/jobs/logs; Q=$S4/jobs/queue; cd $S4
slog() { echo "$(date '+%F %T') supervisor: $*" | tee -a $L/pipeline4.log; }
restarts=0
slog "start (pid $$)"
while :; do
  grep -q "S4_DONE" $L/pipeline4.log && { slog "S4_DONE seen; exiting"; exit 0; }
  for f in $(ls $Q/*.failed 2>/dev/null); do
    n=${f%.failed}; name=$(basename $n); r=$(cat $n.requeues 2>/dev/null | wc -l)
    if [ "$r" -lt 30 ]; then
      echo x >> $n.requeues; cat $n.fails >> $n.fails_old 2>/dev/null; rm -f $n.fails; mv $f $n.job
      slog "requeued $name (requeue $((r+1)); last error: $(grep -E "Error|REFUSING|failed" $L/$name.log | tail -1 | cut -c1-150))"
    else slog "ATTENTION $name failed after 30 requeues; left as .failed"; fi
  done
  if ls $Q/*.job >/dev/null 2>&1 && ! pgrep -f "jobs/extra_worker4.sh" >/dev/null; then
    setsid nohup $S4/jobs/extra_worker4.sh >> $L/extra_worker4.out 2>&1 < /dev/null &
    slog "extra worker started on MIG device 0 port 1284"
  fi
  if ! pgrep -f "^/bin/bash jobs/pipeline4.sh" >/dev/null && ! grep -q "S4_DONE" $L/pipeline4.log; then
    exec 9>$Q/.lock; flock 9
    if ! ls $Q/*.claimed >/dev/null 2>&1; then
      if [ $restarts -lt 20 ]; then
        pkill -f "jobs/extra_worker4.sh"; restarts=$((restarts+1))
        slog "pipeline4 not running and no job running; restart $restarts"
        setsid nohup jobs/pipeline4.sh >> $L/pipeline4.out 2>&1 < /dev/null &
      else slog "ATTENTION pipeline4 restarted 20 times; not restarting"; fi
    fi
    flock -u 9; exec 9>&-
  fi
  sleep 120
done
