#!/bin/bash
# Study 2 job lanes on our slice. Each lane has its own llama-server port and its own study folders, so two lanes
# never write the same runs.jsonl. A job is marked done only if it exits 0; re-running a lane resumes.
#   lanes2.sh pilot-2b | pilot-4b        study 2 pilot (pilot split, seed 11, all 7 conditions)
#   lanes2.sh main-A | main-B            study 2a main (after the prereg2 freeze): A = Qwen-2B then Gemma, B = Qwen-4B
# A file /scratch/inesh/pig_study2/jobs/STOP stops a lane before its next job.
set -uo pipefail
S2=/scratch/inesh/pig_study2; L=$S2/jobs/logs; mkdir -p $L
W="--run-workers 12"
ALL="C,BP,Cn,Cf,Pn,Pf,Cr"
run() { # name port -- args
  local name=$1 port=$2; shift 2
  [ -f $L/$name.done ] && { echo "skip $name (done)"; return 0; }
  [ -f $S2/jobs/STOP ] && { echo "STOP present, not starting $name"; exit 0; }
  echo "$(date '+%F %T') start $name on port $port"
  $S2/jobs/run_job2.sh $name $port "$@" >> $L/$name.log 2>&1
  if tail -1 $L/$name.log | grep -q "exit=0"; then touch $L/$name.done; echo "$(date '+%F %T') $name done";
  else echo "$(date '+%F %T') $name FAILED, lane stopped"; exit 1; fi
}
case $1 in
pilot-2b) run s2_pilot_2b 1250 -- --study s2-pilot-2b --split pilot --models qwen3.5-2b --conditions $ALL --seeds 11 $W ;;
pilot-4b) run s2_pilot_4b 1251 -- --study s2-pilot-4b --split pilot --models qwen3.5-4b --conditions $ALL --seeds 11 $W ;;
main-A)
  run s2_main_2b    1250 -- --study s2-main-2b --split main --models qwen3.5-2b --conditions $ALL $W
  run s2_main_gemma 1250 -- --study s2-main-gemma --split main --models gemma-4-e4b-it --conditions C,BP,Cn,Cf,Pn,Pf --seeds 11 $W ;;
main-B)
  run s2_main_4b    1251 -- --study s2-main-4b --split main --models qwen3.5-4b --conditions $ALL $W ;;
esac
echo "$(date '+%F %T') LANE_$1_DONE"
