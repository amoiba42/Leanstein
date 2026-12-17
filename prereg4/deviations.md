# Study 4 deviations and log

Excluded from the freeze digest (like every `prereg*/deviations.md`); every entry is dated.

## Setup before the freeze (2026-12-16)

- Motivation: a review of studies 1 to 3 noted that the cross-study rule (code only wins while the model-proved share
  is low) was found after the fact. Study 4 tests it prospectively on three model families not used on VeriBench.
- Code: `/scratch/inesh/pig_s4/code` on the workstation. `prl/` and `scripts/` are copied from study 3's frozen
  folder and hash to bd9d6b0ebc49094e (`find prl scripts -name '*.py' | sort | xargs sha256sum | sha256sum`), the
  code that ran study 3 (`results/study3/code_manifest_irel.sha256`). `data/` is study 3's, copied unchanged.
  `lean_env` links to the same Lean 4.24.0 + Mathlib build.
- Models are served by the same llama.cpp build (commit 162e2bb) through the same `lms` stand-in
  (`/scratch/inesh/irel_jobs/bin/lms`), which gained two entries (backup `lms.bak_20261216`). The two new files
  were downloaded from Hugging Face and checked against the repository's LFS SHA-256 (`pig_s4/dl_s4.log`).
- Analysis code is frozen inside this folder (`prereg4/analysis/`). Before the freeze it was dry-run on study 3's
  Qwen3.5-2B and Qwen3.5-4B pilot and main runs: it reproduces study 3's pilot shares (0/29, 3/44) and
  confirmatory differences (+1.4, −5.4 points), and the rule would have predicted both correctly.
- Job scripts (not hashed): `scripts/irel/study4/pipeline4.sh`, `run_job4.sh`.
- Smoke tests (2026-12-16, before the freeze; one plain chat request, no benchmark task): Gemma-4-E4B and
  Phi-4-mini-instruct load through the `lms` stand-in on GPU 0 with 8 slots of 8192 tokens (5.0 GB and 11.3 GB of
  GPU memory) and answer. DeepSeek-Prover-V2-7B has no grouped-query attention: its KV cache needs 3840 MiB per
  8192-token slot, so 8 slots (30 GB) did not fit next to the other jobs on the GPUs. It runs with 3 parallel slots
  (`--run-workers 3`); the analysis plan allows fewer parallel requests, and this changes speed only, not the
  budget, context per request or decoding. Its chat template was checked on the CPU (same llama.cpp build and flags,
  `-ngl 0`): it answers, and the extractor accepts its `lean4` code fences.
- Downloads: the first DeepSeek-Prover-V2-7B download was corrupted (the CDN's HTTP 502 error pages were written
  into the file); it was deleted and downloaded again with `curl -f`, and the SHA-256 matches the repository's.
- Freeze without a power note (2026-12-16): `prl freeze` asks for a pilot power simulation, which studies 2 and 3
  ran after their pilots. In study 4 the pilot comes after the freeze, because it decides the predictions; the main
  runs use all 220 confirmatory families with three seeds, as the primary arms of study 3, so the freeze uses
  `--no-power-note`. For reference, study 3's arms of this size gave 90% intervals of about ±1.8 points.

## Runs

- 2026-12-16 16:36:52: pipeline started (`jobs/pipeline4.sh`); it checked the prereg4 freeze (digest 0e926ceb...)
  before queueing the pilots. Pilot logs print `prereg=unfrozen` because `prl run` records the freeze digest only
  for main and held-out runs (prl/cli.py, as in study 3's pilot); the freeze itself predates every study 4 run
  (FREEZE.json `frozen_at` 16:36:32; pushed to GitHub at 16:36:43 as commit f049d6a).
- 2026-12-17 01:48:06: pilots done (Gemma 20:00, Phi 20:40, DeepSeek-Prover 01:48; each 468 runs). Predictions
  written mechanically by `prereg4/analysis/predict.py`: Gemma-4-E4B 0/130 model-proved -> NI; Phi-4-mini 0/88 ->
  NI; DeepSeek-Prover-V2-7B 1/67 (1.5%) -> no prediction (share between the thresholds). `predictions.json`
  SHA-256 aebafdfb127de9b056924a459f73506a87c60ac2711a5ee67a0d4dc8c184c003. Committed and pushed before any main
  run; the main runs start only after `jobs/PREDICTIONS_PUSHED` (which records the commit) is created.
- Earlier load failures (out of GPU memory while other jobs held the device): Phi pilot once (18:16), DeepSeek pilot
  once (18:44); both requeued and completed on retry. No run was lost or repeated.
- 2026-12-17 01:59-06:08: every main job was refused by `prl run` ("prereg/ differs from FREEZE.json:
  analysis/__pycache__/common.cpython-312.pyc"): running the frozen `predict.py` had written a Python bytecode cache
  inside `prereg4/analysis/`. No main run was executed (no `runs/s4-main-*` folder existed). The cache folder was
  deleted (the frozen files themselves never changed; the freeze check passes again with digest 0e926ceb), the job
  scripts now set `PYTHONDONTWRITEBYTECODE=1`, and the pipeline was restarted at the main stage; the pilots and
  predictions were not rerun.
- 2026-12-17 12:56: a supervisor (`jobs/supervisor4.sh`) now runs beside the pipeline. It requeues any job the
  pipeline gave up on, restarts the pipeline if it stops before S4_DONE (only when no job is running), and runs a
  second worker on GPU 1's MIG device 0 (`jobs/extra_worker4.sh`, port 1284), which uses the pipeline's own job
  definitions. This changes where and when jobs run, not how: same commands, models, settings and freeze check.
