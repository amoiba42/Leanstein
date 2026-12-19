#!/bin/bash
# Post-hoc check for review: study 2 with the 600 s inference cap lifted (exploratory, logged in prereg2/deviations.md).
# Copies study 2's code, data and configuration byte for byte from the frozen study 2 folder into its own folder and
# changes one value: budget.max_infer_s (600 -> 1000000), so only 8 generations and 48k tokens bind. Run once.
set -euo pipefail
S2=/scratch/inesh/pig_study2; D=/scratch/inesh/pig_s2nt
[ -e $D ] && { echo "$D exists"; exit 1; }
mkdir -p $D/jobs/logs
cp -a $S2/prl $S2/scripts $S2/pyproject.toml $S2/data $S2/prereg $S2/prereg2 $S2/CODE_SHA256 $S2/cache $D/
ln -s /scratch/inesh/Leanstein/lean_env $D/lean_env
find $D -name __pycache__ -prune -exec rm -rf {} +
grep -n "max_infer_s: 600" $D/prereg2/study.yaml
sed -i 's/^\(  max_infer_s:\) 600\b/\1 1000000/' $D/prereg2/study.yaml
diff <(cd $S2 && find prl scripts data prereg -type f -not -path '*__pycache__*' -exec sha256sum {} + | sort -k2) \
     <(cd $D  && find prl scripts data prereg -type f -not -path '*__pycache__*' -exec sha256sum {} + | sort -k2) && echo "code, data, prereg identical"
diff -r -x __pycache__ $S2/prereg2 $D/prereg2 || true
echo "setup done: $D"
