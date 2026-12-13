#!/bin/bash
# Study 3 job lanes on our slice (own ports 1270/1271, own study folders). A job is marked done only if it exits 0;
# re-running a lane resumes.
#   lanes3.sh pilot-2b | pilot-4b    study 3 pilot (pilot split, seed 11, the 6 conditions)
#   lanes3.sh main-A | main-B        study 3 main (after the prereg3 freeze): A = Qwen-2B then Qwen-4B Q8 (seed 11,
#                                    Cn/Cf/Pn/Pf), B = Qwen-4B
# A file /scratch/inesh/pig_vb/code/jobs/STOP stops a lane before its next job.
set -uo pipefail
S3=/scratch/inesh/pig_vb/code; L=$S3/jobs/logs; mkdir -p $L
W="--run-workers 12"
ALL="C,BP,Cn,Cf,Pn,Pf"
run() { # name port -- args
  local name=$1 port=$2; shift 2
  [ -f $L/$name.done ] && { echo "skip $name (done)"; return 0; }
  [ -f $S3/jobs/STOP ] && { echo "STOP present, not starting $name"; exit 0; }
  echo "$(date '+%F %T') start $name on port $port"
  $S3/jobs/run_job3.sh $name $port "$@" >> $L/$name.log 2>&1
  if tail -1 $L/$name.log | grep -q "exit=0"; then touch $L/$name.done; echo "$(date '+%F %T') $name done";
  else echo "$(date '+%F %T') $name FAILED, lane stopped"; exit 1; fi
}
case $1 in
pilot-2b) run s3_pilot_2b 1270 -- --study s3-pilot-2b --split pilot --models qwen3.5-2b --conditions $ALL --seeds 11 $W ;;
pilot-4b) run s3_pilot_4b 1271 -- --study s3-pilot-4b --split pilot --models qwen3.5-4b --conditions $ALL --seeds 11 $W ;;
main-A)
  run s3_main_2b    1270 -- --study s3-main-2b --split main --models qwen3.5-2b --conditions $ALL $W
  run s3_main_4b_q8 1270 -- --study s3-main-4b-q8 --split main --models qwen3.5-4b-q8 --conditions Cn,Cf,Pn,Pf --seeds 11 $W ;;
main-B)
  run s3_main_4b    1271 -- --study s3-main-4b --split main --models qwen3.5-4b --conditions $ALL $W ;;
esac
echo "$(date '+%F %T') LANE_$1_DONE"
