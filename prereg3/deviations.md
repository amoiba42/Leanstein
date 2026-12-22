# Study 3 decisions and deviations (not part of the freeze hash)

## Disclosure

- **Origin.** Study 3 was planned after studies 1 and 2 had results. Study 1's results were known; study 2's
  main results were not yet known. It responds to two limitations of studies 1 and 2:
  - a single benchmark (VERINA);
  - 4-bit models only.
- **Design.** Study 2's design is reused unchanged so that no choice is tuned to VeriBench.

## Decisions made before any study 3 run (2026-12-11)

| decision | reason |
|---|---|
| VeriBench v1.3 as the second benchmark (harbor-datasets commit b47942cf) | Lean 4 + Mathlib tasks with a reference implementation and a written specification, like VERINA. CLEVER was ruled out: it has no Lean reference implementations. |
| Specification copied verbatim, including VeriBench's existential "witness" properties | Dropping or rewriting properties would change what "verified" means. |
| VeriBench's `Pre` and `Post_prop` get `@[reducible, simp]` | VERINA puts the same attributes on its precondition and postcondition. The test generator proves preconditions with `decide`/`simp` and needs to unfold `Pre`. The statements are unchanged. |
| Faithfulness check: VeriBench's gold proof must prove the converted theorem | 252 of 254 eligible references pass. In the 2 failures the error is inside VeriBench's proof script ("No goals to be solved"; a type mismatch at `Nat.ne_zero_of_lt`; `results/veribench/build.jsonl`). VeriBench targets Lean 4.22, and we did not try to repair its proofs. Both families are excluded. |
| Pilot drawn per VeriBench set; no held-out split | VERINA's split code stratifies by its own basic/advanced tiers, which VeriBench does not have. Study 3 is itself out of benchmark. |
| Study 2's exploratory arm Cr is not repeated | It costs compute and has no confirmatory role. |
| Precision arm: Qwen3.5-4B Q8_0, seed 11, Cn/Cf/Pn/Pf | Tests whether 4-bit quantisation drives the result, with weights and conversion held fixed. |
| Larger-model arm: Qwen3.5-35B-A3B Q4_K_M, seed 11, Cn/Cf/Pn/Pf (added 2026-12-11, during the pilot, before the freeze) | Tests whether the result holds for a larger model. The mixture-of-experts model is chosen because its ~3B active parameters let it finish on the shared slice before the deadline; a dense 27B would not. Weights are stored on /data (the shared /scratch disk is 99% full). |
| Separate code folder on IREL (`/scratch/inesh/pig_vb/code`) | Study 2's code folder stays byte-identical to its logged hash while study 2 runs. |

## Code changes relative to study 2's code

Neither change alters VERINA behaviour; tests in `tests/`.

- **`prl/testgen/hidden.py`.** When a family has no VERINA `test.json`, visible inputs are parsed back from their
  Lean literals.
- **`prl/testgen/literals.py`.** Adds the parser for those literals. Its inverse round-trip is tested on every
  supported type.

## Infrastructure

- **Shared slice.** Study 2's main runs were still running on the same slice when study 3's data were built and
  its natural bugs generated. Wall-clock times of study 3 are therefore not comparable with study 2's. Tokens
  and success are unaffected.

## Data built before the pilot (2026-12-11, IREL; logs in /scratch/inesh/pig_vb)

- Natural bugs: 61 instances from the two generators (qwen3.5-0.8b, qwen3.5-9b; study 1 settings).
- Splits (`scripts/veribench/make_splits.py`, seed 2026): pilot 20 families (39 instances), main 232 families
  (454 instances), no held-out split.
- Bug-pool rule, applied mechanically before any run (`scripts/veribench/pool_decision.py`,
  `results/study3/pool_decision.json`):
  - Natural bugs cover 53 main families (59 instances), which is below the threshold of 60.
  - The confirmatory pool is therefore natural ∪ mutant: 220 main families, 454 instances (395 mutant, 59 natural).
- Study 3 code hash (sha256 over the `prl/` and `scripts/` sources): 85732b107370a477.
- Citation correction (2026-12-11, after the freeze; wording only, no effect on the design or analysis):
  `analysis_plan.md` cites VeriBench as "Miranda et al., ICML 2026". Its ICML listing
  (https://icml.cc/virtual/2026/82455) shows a poster at the 3rd AI for Math Workshop at ICML 2026, not a
  main-conference paper. The paper cites it as a workshop paper.
- Larger-model arm hardware (2026-12-11, infrastructure only; no change to design or analysis): other users' jobs
  filled both of GPU 1's 48 GB slices, so the 35B lane was changed to start on whichever device first had 25 GB free:
  GPU 0 (whole card, same RTX PRO 6000 model; the user confirmed we may use it) or either GPU 1 slice. It started on
  GPU 1 MIG device 1 at 23:08:03 and completed 11 runs (8 verified repairs, 3 out of budget; 36 attempts, none with
  an error). The lane was then restarted to add GPU 0, which stopped that runner, and it resumed on GPU 0 at 23:09:28
  with the remaining 1805 runs. Same weights (sha256 f25d6091...), llama.cpp commit 162e2bb2, code 85732b107370a477
  and prereg digest. Scripts: jobs/lane_large.sh, jobs/run_job3_slice.sh.
- Infrastructure re-run (2026-12-12, as the plan prescribes: "Infrastructure errors are re-run"): one main run
  (s3-main-2b, condition C, seed 23, instance vb__memory_bugs_set_real__my_cpython_deque_empty_recenter__mut__boolop__1)
  ended at 2026-12-11 14:32 in a verify-cache rename race (FileNotFoundError on the .tmp file), with no model result.
  It was re-run on 2026-12-12 at 12:24 (verified repair), and the pipeline tail (re-verify, analysis, precision arm)
  was repeated unchanged (jobs/rerun_infra.sh). Only the run count changed (16343 -> 16344); the confirmatory,
  secondary and precision tables are byte-identical. No other job in studies 2 or 3 had an infrastructure failure.
- Post-hoc additions after review of the results (2026-12-14, before any of the runs below existed; all are
  exploratory, unadjusted and reported as such; no confirmatory test, margin or table changes):
  - Dense mid-size arm: Qwen3.5-9B (Q4_K_M, sha256 cd76ec20..., same weights as the natural-bug generator) on the
    main split, conditions Cn/Cf/Pn/Pf, seeds 11, 23 and 37, same budget, prompts, judge and portfolio. Motivation:
    the 35B arm is a mixture-of-experts model with about 3B active parameters, so size and architecture are
    confounded. Because Qwen3.5-9B also generated some natural bugs, it is also analysed without the instances it
    generated. Runs: study folders s3-main-9b-a (seeds 11, 37, GPU 1 MIG device 0) and s3-main-9b-b (seed 23,
    GPU 1 MIG device 1); script jobs/lane_9b.sh.
  - Sensitivity analyses computed from the existing logs: the H1 verdict at margins of 2.5, 5 and 10 points; a
    natural-bugs-only analysis; a bootstrap that resamples VeriBench sets (aerospace, finance, ...) and families
    within them; tokens per run and per attempt next to tokens per verified repair; a blinded specification-gaming
    audit on a VeriBench sample. Script: scripts/sensitivity.py.
- Code hash correction (recorded 2026-12-16; found while checking the code hash against the frozen folder):
  - The code hash 85732b107370a477 logged above and printed by every study 3 job is the content of the file
    CODE_SHA256, which jobs/pipeline3.sh wrote once at 2026-12-11 12:58:02 with
    `find prl scripts -name '*.py' | sort | xargs sha256sum | sha256sum | cut -c1-16`. At 13:06:51, during the
    pilot and before the freeze (13:42:12) and before any main run, one line was added to prl/models/registry.py:
    the ROLES entry for qwen3.5-35b-a3b (model metadata: role, family, size, download repository). No other file
    under prl/ or scripts/ changed after 12:58:02 (checked by inode change time). Removing that line gives
    85732b107370a477 again.
  - The code that ran every study 3 main run (the 2B and 4B arms, the 8-bit, 35B and 9B arms) therefore hashes to
    bd9d6b0ebc49094e. Its per-file listing is results/study3/code_manifest_irel.sha256, taken from the frozen folder
    on 2026-12-16; the SHA-256 of that file is the code hash. The job logs still print 85732b107370a477 because they
    read CODE_SHA256, which was not rewritten.
  - The hash describes the frozen folder on IREL, not this repository. Checked against that listing, every file
    under prl/ here is identical. One file differs: scripts/study2_analysis.py, whose LaTeX helpers (tex(), NICE)
    were extended for the paper after the freeze; its analysis comes from prl/analysis/study2.py, which is
    identical. Seven post-hoc scripts are not in the frozen folder: scripts/audit/{make_blind_packet,score_blind,
    score_veribench,veribench_sample}.py, scripts/crossover_table.py, scripts/sensitivity.py and
    scripts/veribench/paper_tex.py. They only read logs and results. Recompute with
    `sha256sum -c results/study3/code_manifest_irel.sha256`.
- Review of the post-hoc analyses (2026-12-16, before any audit rating; exploratory):
  - The set-level bootstrap resamples sets and then families within sets, which counts within-set variance twice
    and is conservative. sensitivity.py now also reports leave-one-set-out differences (results/sensitivity/loso.csv)
    and the number of sets.
  - The crossover table mixes arms with three seeds and with one seed. sensitivity.py now also reports every arm at
    seed 11 alone (results/sensitivity/seed11.csv), with the model-proved share at that seed. The paper presents the
    model-proved share as the mechanism of the crossover, not as an independent predictor, because it is measured
    on the same runs as the difference.
  - Natural-bug-only results are reported as estimates with intervals, without a verdict.
  - The VeriBench audit sample was redrawn before any rating. Instead of an equal draw within each arm, each arm's
    25 runs are stratified by specification type and the 13 come from partial specifications (no `↔` in the
    postcondition: bounds, fixed-point identities and existential witness properties only), where specification
    gaming is possible; these are about 10% of the distinct successful programs. 125 runs give 114 distinct
    programs (54 partial, 60 exact). Statistics fixed before rating: results/audit_veribench/analysis_plan.md
    (sha256 d7aed40bcdf9c1bc...): majority of three raters; per stratum the flagged count with an exact 95%
    interval, or the one-sided 95% upper bound when none is flagged; a stratum-weighted rate over all distinct
    successful programs; Gwet's AC1 as the agreement statistic, Fleiss' kappa for reference only.
    Script: scripts/audit/score_veribench.py.
  - The first blind audit's open flag (item I045) was adjudicated by evaluating the program in Lean:
    results/audit_blind/round_2026-12-11/adjudication.md. It is not specification gaming.

## Post-hoc: seeds 23 and 37 for the precision and larger-model arms (2026-12-18, exploratory)

Logged before any of these runs. Review pointed out that the 8-bit arm (Qwen3.5-4B Q8_0) and the larger-model arm
(Qwen3.5-35B-A3B) rest on seed 11 alone although they carry the largest deficits of code only. Both arms are re-run
with seeds 23 and 37 on the same four cells (Cn, Cf, Pn, Pf), main split, bug pool, code
(`/scratch/inesh/pig_vb/code`, unchanged), frozen prereg3 configuration and weights as their seed-11 runs, in new
study folders `runs/s3-main-4b-q8-s23`, `-s37`, `runs/s3-main-35b-s23`, `-s37` (`scripts/irel/study3/lane_seeds.sh`).
They are secondary and exploratory, reported next to the seed-11 results and pooled with them over three seeds, and
nothing in the confirmatory study 3 analysis changes.

## Post-hoc check: the 1,536-token completion cap on VeriBench (2026-12-22, exploratory)

Logged before any of its runs, in response to a review comment asking for the completion-cap check of study 2
(`prereg2/deviations.md`, same date) on VeriBench too. Study 3's four 2x2 cells (Cn, Cf, Pn, Pf) are re-run for
Qwen3.5-4B (seeds 11, 23, 37, main split, bug pool as frozen) with `budget.max_completion_tokens` 1536 -> 4096 and,
as in the study 2 check, without the inference-time cap (`budget.max_infer_s` 600 -> 1000000); the 8 generations
and the 48k-token budget per run are unchanged. Because a longer completion needs more context, the copied harness
loads the model with 16,384 tokens of context per parallel slot instead of 8,192 (`prl/models/lmstudio.py`,
`ensure_loaded` default); context size does not change sampling. Code, data, prompts, portfolio and judge are
otherwise byte for byte those of `/scratch/inesh/pig_vb/code` (copied to `/data/inesh_s3tok`,
`scripts/irel/study3_tokcap/`). Each seed and cell runs as its own study folder (`runs/s3tok-4b-s<seed>-<cell>`).
The runs carry `prereg=unfrozen`, are exploratory, never replace the confirmatory runs, and are compared with study
3's runs of the same cells, seeds and families (H1 at the 5-point margin, token ratio as H2), reporting the calls cut
at the new cap and the runs the 48k-token budget stopped. Since two caps change at once, a change in the verdict
would not say which cap caused it.
