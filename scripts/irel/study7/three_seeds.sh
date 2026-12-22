#!/bin/bash
# Exploratory three-seed analysis of study 7 (prereg7/deviations.md, "Added seeds 23 and 37").
# The frozen analyze.py writes to <code>/results/study7, which holds the confirmatory seed-11 result, so it is run
# unchanged from a copy of the code folder whose runs/ links to the real runs. Outputs:
#   results/study7_3seeds (seeds 11, 23, 37 pooled; family score = mean over seeds)
#   results/study7_seed23, results/study7_seed37 (one seed each, for the per-seed differences)
# The on/off table in these outputs compares pooled reasoning-on seeds with seed-11 reasoning-off runs; use the
# confirmatory seed-11 on/off table instead.
set -euo pipefail
C=/data/inesh_pig7/code; W=/data/inesh_pig7/an3
rm -rf "$W"; mkdir -p "$W"
( cd "$C" && tar --exclude=./runs --exclude=./results -cf - . ) | ( cd "$W" && tar -xf - )
ln -s "$C/runs" "$W/runs"
cd "$W"
export PRL_PREREG=prereg7
run() { rm -rf results/study7; /scratch/inesh/Leanstein/.venv/bin/python prereg7/analysis/analyze.py --runs "$1" --study3 /scratch/inesh/pig_vb/code/runs --study5 /scratch/inesh/pig_s5/code/runs > /dev/null; mkdir -p "$C/results/$2"; cp results/study7/* "$C/results/$2/"; echo "wrote $2"; }
run 'runs/s7-*' study7_3seeds
run 'runs/s7-*-s23' study7_seed23
run 'runs/s7-*-s37' study7_seed37
