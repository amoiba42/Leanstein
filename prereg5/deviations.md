# Study 5 deviations

Every departure from `prereg5/analysis_plan.md`, with its reason. This file is excluded from the freeze hash.

| Date | Deviation | Reason |
|---|---|---|
| 2026-12-18 | Frozen with `--no-power-note` | Study 5 has no pilot: its comparison cells are study 3's existing runs and nothing is tuned |

## Re-verification of cascade runs (2026-12-18, after all study 5 runs)

`scripts/reverify.py` re-checked every logged success in the mode of the run's condition. For K that is the
code-only mode, so the 198 successes reached in the cascade's proof phase (whose answer contains a proof, as the
Pf prompt requires) were rejected by the static check `proof_in_code_only_condition`, a fault of the re-verifier, not
of the runs. The script now uses the mode of the phase logged with the successful attempt (`phase`: Cf or Pf), and
the re-verification was repeated in a copy of the study folder (`/scratch/inesh/pig_s5_rv`; prl/ identical, only
scripts/reverify.py changed) into `results/reverify_study5`. No run, run log or analysis input changed.
