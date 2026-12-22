#!/bin/bash
# Post-hoc check for review: study 2's 2x2 cells for Qwen3.5-4B with the completion cap raised (exploratory, logged in
# prereg2/deviations.md, 2026-12-22). Copies the no-time-cap re-run folder byte for byte and changes two values:
# budget.max_completion_tokens (1536 -> 4096) and the per-slot context in ensure_loaded (8192 -> 16384). Run once.
set -euo pipefail
B=/scratch/inesh/pig_s2nt; D=/data/inesh_s2tok
[ -e $D ] && { echo "$D exists"; exit 1; }
mkdir -p $D/jobs/logs
cp -a $B/prl $B/scripts $B/pyproject.toml $B/data $B/prereg $B/prereg2 $B/CODE_SHA256 $B/cache $D/
ln -s /scratch/inesh/Leanstein/lean_env $D/lean_env
find $D -name __pycache__ -prune -exec rm -rf {} +
sed -i 's/^\(  max_completion_tokens:\) 1536\b/\1 4096/' $D/prereg2/study.yaml
sed -i 's/def ensure_loaded(self, key: str, ctx: int = 8192,/def ensure_loaded(self, key: str, ctx: int = 16384,/' $D/prl/models/lmstudio.py
grep -n "max_completion_tokens\|max_infer_s" $D/prereg2/study.yaml
grep -n "def ensure_loaded" $D/prl/models/lmstudio.py
diff <(cd $B && find prl scripts data prereg -type f -not -path '*__pycache__*' -exec sha256sum {} + | sort -k2) \
     <(cd $D && find prl scripts data prereg -type f -not -path '*__pycache__*' -exec sha256sum {} + | sort -k2) || true
diff -r -x __pycache__ $B/prereg2 $D/prereg2 || true
echo "setup done: $D"
