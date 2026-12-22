#!/bin/bash
# Post-hoc check for review: study 3's 2x2 cells (VeriBench) for Qwen3.5-4B with the completion cap raised and no
# time cap (exploratory, logged in prereg3/deviations.md, 2026-12-22). Copies the study 3 folder byte for byte and
# changes three values: budget.max_completion_tokens (1536 -> 4096), budget.max_infer_s (600 -> 1000000) and the
# per-slot context in ensure_loaded (8192 -> 16384). Run once.
set -euo pipefail
B=/scratch/inesh/pig_vb/code; D=/data/inesh_s3tok
[ -e $D ] && { echo "$D exists"; exit 1; }
mkdir -p $D/jobs/logs $D/runs
cp -a $B/prl $B/scripts $B/pyproject.toml $B/data $B/prereg $B/prereg2 $B/prereg3 $B/CODE_SHA256 $B/cache $D/
ln -s /scratch/inesh/Leanstein/lean_env $D/lean_env
find $D -name __pycache__ -prune -exec rm -rf {} +
sed -i 's/^\(  max_completion_tokens:\) 1536\b/\1 4096/; s/^\(  max_infer_s:\) 600\b/\1 1000000/' $D/prereg3/study.yaml
sed -i 's/def ensure_loaded(self, key: str, ctx: int = 8192,/def ensure_loaded(self, key: str, ctx: int = 16384,/' $D/prl/models/lmstudio.py
grep -n "max_completion_tokens\|max_infer_s" $D/prereg3/study.yaml
grep -n "def ensure_loaded" $D/prl/models/lmstudio.py
diff <(cd $B && find prl scripts data prereg prereg2 -type f -not -path '*__pycache__*' -exec sha256sum {} + | sort -k2) \
     <(cd $D && find prl scripts data prereg prereg2 -type f -not -path '*__pycache__*' -exec sha256sum {} + | sort -k2) || true
diff -r -x __pycache__ $B/prereg3 $D/prereg3 || true
echo "setup done: $D"
