#!/bin/bash
# Study 6 folders: study 5's code (hash f86144b026ef5df3, unchanged) with the VeriBench data of study 3 or the VERINA
# data of study 2, but WITHOUT their bug instances (study 6 collects its own natural bugs), plus prereg6/prereg6v.
# Run once. Upload dir $UP holds prereg6/, prereg6v/ and the job scripts.
set -euo pipefail
S5=/scratch/inesh/pig_s5/code; UP=/data/inesh_pig6/upload; R=/data/inesh_pig6
mk() { local D=$1 SRC=$2
  [ -e $D ] && { echo "$D exists"; exit 1; }
  mkdir -p $D/jobs/logs $D/jobs/queue $D/runs/phase0 $D/results
  cp -a $S5/prl $S5/scripts $S5/pyproject.toml $S5/tests $D/
  mkdir -p $D/data && cp -a $SRC/data/families $SRC/data/hidden $SRC/data/splits.json $D/data/
  [ -d $SRC/data/provenance ] && cp -a $SRC/data/provenance $D/data/ || true
  mkdir -p $D/data/instances
  cp -a $SRC/cache $D/cache
  ln -s /scratch/inesh/Leanstein/lean_env $D/lean_env
  ln -s /scratch/inesh/pig_s5/code/third_party $D/third_party 2>/dev/null || true
  cp -a $UP/prereg6 $UP/prereg6v $D/
  cp $UP/*.sh $D/jobs/ 2>/dev/null || true
  find $D -name __pycache__ -prune -exec rm -rf {} +
  (cd $D && find prl scripts -name '*.py' | sort | xargs sha256sum | sha256sum | cut -c1-16 > CODE_SHA256)
  echo "$D code $(cat $D/CODE_SHA256)"; }
mk $R/vb /scratch/inesh/pig_vb/code
mk $R/verina /scratch/inesh/pig_s2nt
