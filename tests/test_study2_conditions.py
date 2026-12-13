"""Study 2 ablation conditions (Cn, Cf, Pn, Pf, Cr) and import normalisation, with fakes (no Lean, no LLM).

The prompts live in prereg2/prompts, so the prompt module is pointed there for these tests only.
"""
from __future__ import annotations

import dataclasses

import pytest

from prl.conditions import protocols as PR
from prl.conditions.protocols import normalize_imports, run_condition
from prl.config import PATHS, ROOT
from prl.lean.verify import VerifyResult, classify_failure
from prl.models import prompts as P

from test_protocols_driver import CFG, FAM, GOOD, INST, Comp, FakeGen, FakeJudge, _out

STUDY2 = ("Cn", "Cf", "Pn", "Pf", "Cr")
PROOF2 = ("Pn", "Pf")


@pytest.fixture(autouse=True)
def prereg2_prompts(monkeypatch):
    monkeypatch.setattr(P, "PATHS", dataclasses.replace(PATHS, prompts=ROOT / "prereg2" / "prompts"))
    P._tmpl.cache_clear()
    yield
    P._tmpl.cache_clear()


class ProofStuckJudge(FakeJudge):
    """Code passes every test, but neither the portfolio nor the model proof closes the theorem."""

    def verify(self, fam, cand, mode, *, tests="all", skip_static=False, full_vector=False):
        vr = VerifyResult(mode, True, [], compile_ok=True, visible_pass=True, hidden_pass=True, test_vector=[True])
        vr.entry_goals = {"simp": "a b : Int\n⊢ a * b < 0 ↔ False"}
        if mode == "portfolio_then_model":
            vr.proof_errors = ["line 9: unsolved goals"]
            vr.model_proof_ok = False
        vr.failure_kind = classify_failure(vr)
        return vr


class RecordingJudge(FakeJudge):
    def __init__(self):
        self.seen: list[dict] = []

    def verify(self, fam, cand, mode, **kw):
        self.seen.append(dict(cand))
        return super().verify(fam, cand, mode, **kw)


@pytest.mark.parametrize("cond", STUDY2)
def test_study2_success_stops_early(cond):
    g = FakeGen(succeed_at=3, proof=cond in PROOF2)
    rr = run_condition(cond, INST, FAM, "m", 11, CFG, FakeJudge(), g)
    assert rr.success and rr.success_idx == 2 and len(rr.attempts) == 3


@pytest.mark.parametrize("cond", STUDY2)
def test_study2_cells_sample_one_answer_per_turn(cond):
    """No pairs: every attempt gets its own feedback turn (history grows by one per attempt)."""
    g = FakeGen(succeed_at=None, proof=cond in PROOF2)
    rr = run_condition(cond, INST, FAM, "m", 11, CFG, FakeJudge(), g)
    assert len(rr.attempts) == 8
    assert all(a["feedback_chars"] > 0 for a in rr.attempts)
    # turn t sees min(t, history_turns) previous (answer, feedback) pairs
    assert [len(m) for m in g.calls[:4]] == [2, 4, 6, 6]


def test_modes_match_the_design():
    assert {PR.MODE[c] for c in ("Cn", "Cf", "Cr")} == {"portfolio"}
    assert {PR.MODE[c] for c in PROOF2} == {"portfolio_then_model"}
    assert PR.MODE["Pn"] == PR.MODE["BP"]


def test_prompts_differ_only_in_the_two_factors():
    v = P.make_view(FAM, INST.start["code_aux"], INST.start["code"], INST.kind)
    txt = {c: P.initial_user(v, c, "w") for c in ("C", "BP", *STUDY2)}
    task = P.task_block(v)
    assert all(t.startswith(task) for t in txt.values())  # same task information everywhere
    assert txt["Cf"] == txt["C"] and txt["Pn"] == txt["BP"]  # anchors keep their study 1 wording
    friendly = "simple enough for Lean's automatic tactics"
    assert friendly in txt["Cf"] and friendly in txt["Pf"] and friendly in txt["Cr"]
    assert friendly not in txt["Cn"] and friendly not in txt["Pn"]
    assert "Do NOT write any theorem" in txt["Cn"] and "Do NOT write any theorem" in txt["Cf"]
    assert "a proof of the theorem" in txt["Pn"] and "a proof of the theorem" in txt["Pf"]


@pytest.mark.parametrize("cond", ("Cn", "Cf", "Pn", "Pf"))
def test_all_four_cells_get_the_portfolio_hint(cond):
    g = FakeGen(succeed_at=None, proof=cond in PROOF2)
    run_condition(cond, INST, FAM, "m", 11, CFG, ProofStuckJudge(), g)
    fb = g.calls[1][-1]["content"]  # feedback after the first answer
    assert "could not prove the specification" in fb and "a * b < 0" in fb
    if cond in PROOF2:
        assert "Lean errors in your proof" in fb and "unsolved goals" in fb
        assert "Output the two ```lean blocks again" in fb
    else:
        assert "Lean errors" not in fb and "Do NOT write any proof" in fb


def test_bp_feedback_is_unchanged_without_hint():
    g = FakeGen(succeed_at=None, proof=True)
    run_condition("BP", INST, FAM, "m", 11, CFG, ProofStuckJudge(), g)
    fb = g.calls[1][-1]["content"]
    assert "could not prove the specification" not in fb and "The proof does not check" in fb


def test_normalize_imports_removes_only_import_lines():
    cand = {"code_aux": "import Mathlib\nimport Mathlib.Tactic\ndef h (x : Int) : Int := x\n", "code": "h a",
            "proof_aux": "", "proof": "-- import is fine in a comment\nsimp"}
    out, n = normalize_imports(cand)
    assert n == 2
    assert out["code_aux"] == "def h (x : Int) : Int := x\n"
    assert out["proof"] == cand["proof"] and out["code"] == "h a"


def test_normalisation_is_applied_before_the_judge_and_logged():
    class ImportGen(FakeGen):
        def complete(self, model, messages, **kw):
            self.calls.append(messages)
            # the study 1 pattern: `import` above helper definitions (it lands in code_aux)
            return Comp(_out(GOOD).replace("```lean\n", "```lean\nimport Mathlib\n\ndef prlHelper (x : Int) : Int := x\n\n", 1))

    j = RecordingJudge()
    rr = run_condition("Cn", INST, FAM, "m", 11, {**CFG, "normalize_imports": True}, j, ImportGen())
    assert rr.success
    assert all("import" not in c["code_aux"] for c in j.seen)
    assert rr.attempts[0]["import_lines_removed"] == 1
    j2 = RecordingJudge()
    rr2 = run_condition("Cn", INST, FAM, "m", 11, CFG, j2, ImportGen())  # study 1 default: untouched
    assert "import_lines_removed" not in rr2.attempts[0]
    assert any("import Mathlib" in (c["code_aux"] + c["code"]) for c in j2.seen)


def test_prereg2_study_config_loads_and_keeps_the_study1_portfolio():
    from prl.config import ROOT, load_yaml, sha256_file, study_config
    cfg = study_config(str(ROOT / "prereg2" / "study.yaml"))
    assert cfg["normalize_imports"] is True
    assert {"Cn", "Cf", "Pn", "Pf"} <= set(cfg["conditions"])
    assert sha256_file(ROOT / "prereg2" / "portfolio.yaml") == sha256_file(ROOT / "prereg" / "portfolio.yaml")
    assert load_yaml(ROOT / "prereg" / "study.yaml").get("normalize_imports") is None  # study 1 untouched
