#!/bin/bash
# Study 5 folder on IREL: study 4's code folder (= study 3's code, hash bd9d6b0ebc49094e) without its runs, plus the
# cascade files from the research repo (uploaded to $UP): prl/conditions/protocols.py, prl/models/prompts.py,
# tests/test_cascade.py and prereg5/ (frozen). Run once.
set -euo pipefail
S4=/scratch/inesh/pig_s4/code; D=/scratch/inesh/pig_s5/code; UP=/scratch/inesh/pig_s5/upload
[ -e $D ] && { echo "$D exists"; exit 1; }
mkdir -p $D/jobs/logs $D/jobs/queue $D/runs
cp -a $S4/prl $S4/scripts $S4/pyproject.toml $S4/data $S4/cache $D/
[ -d $S4/tests ] && cp -a $S4/tests $D/ || true
ln -s /scratch/inesh/Leanstein/lean_env $D/lean_env
find $D -name __pycache__ -prune -exec rm -rf {} +
cp $UP/protocols.py $D/prl/conditions/protocols.py
cp $UP/prompts.py $D/prl/models/prompts.py
cp -a $UP/prereg5 $D/prereg5
mkdir -p $D/tests && cp $UP/test_cascade.py $D/tests/
cp $UP/pipeline5.sh $D/jobs/
cd $D && find prl scripts -name '*.py' | sort | xargs sha256sum | sha256sum | cut -c1-16 > CODE_SHA256
echo "code $(cat CODE_SHA256)"
diff -rq $S4/prl $D/prl -x __pycache__ || true
PYTHONDONTWRITEBYTECODE=1 PRL_PREREG=prereg5 /scratch/inesh/Leanstein/.venv/bin/python -c "from prl.prereg import freeze_status; print('prereg5 freeze:', freeze_status())"
