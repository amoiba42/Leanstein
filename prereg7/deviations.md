# Study 7 deviations log

Every departure from `analysis_plan.md` is recorded here with its date and reason, before the affected runs where
possible.

## Re-freeze before any run (2026-12-20)

The first freeze (digest 72ebbd24..., 2026-12-19 22:41) put `subset` at the top level of `study.yaml`, which the
harness's config loader rejects, so every job stopped at start-up and no run was made (logs/s7-4b-s11.log). We moved
the same setting (`{families: 60, seed: 7}`) under `analysis:` and updated `analysis/subset.py` to read it there;
nothing else changed, and `subset.txt` (the 60 families) is byte-identical. The folder was frozen again before any run.
