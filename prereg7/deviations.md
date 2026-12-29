# Study 7 deviations log

Every departure from `analysis_plan.md` is recorded here with its date and reason, before the affected runs where
possible.

## Re-freeze before any run (2026-12-20)

The first freeze (digest 72ebbd24..., 2026-12-19 22:41) put `subset` at the top level of `study.yaml`, which the
harness's config loader rejects, so every job stopped at start-up and no run was made (logs/s7-4b-s11.log). We moved
the same setting (`{families: 60, seed: 7}`) under `analysis:` and updated `analysis/subset.py` to read it there;
nothing else changed, and `subset.txt` (the 60 families) is byte-identical. The folder was frozen again before any run.

## Added seeds 23 and 37 (2026-12-22, exploratory)

Logged before any of their runs, in response to review comments that one seed leaves study 7's intervals wide. Both
models (qwen3.5-4b-think, qwen3.5-9b-think) are run again with seeds 23 and 37 on the same three conditions (Cf, Pf,
K), the same 60 families (`subset.txt`, unchanged), the same frozen configuration, code folder (`/data/inesh_pig7/code`)
and server launcher as their seed-11 runs, in new study folders `runs/s7-4b-s23`, `-s37`, `runs/s7-9b-s23`, `-s37`
(`scripts/irel/study7/seeds.sh`). The confirmatory study 7 result stays the seed-11 analysis; the three-seed result
is exploratory and reported next to it (H7a at the 5-point margin and the cost ratio, family score averaged over
seeds as in studies 2 to 5). The reasoning-off comparison stays on seed 11, the only seed of its study 5 controls.

## Post hoc diagnostic after review (2026-12-29, exploratory)

Added after the results, in response to reviews; no run was added or changed. `scripts/diagnostics/
cascade_switch.py` compares K's runs that switched to the proof prompt with Pf on the same instance and seed, given
the generations K had left, and counts completions cut at the completion-token cap in each. Output:
`results/diagnostics/cascade_switch.csv`.
