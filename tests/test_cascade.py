"""Study 5 cascade K: code only (exactly Cf) until an answer passes every test but the portfolio cannot prove it, then
code + proof (exactly Pf). Fakes only (no Lean, no LLM); prompts from prereg5/prompts."""
from __future__ import annotations

import dataclasses

import pytest
from test_protocols_driver import CFG, FAM, INST, FakeGen, FakeJudge
from test_study2_conditions import ProofStuckJudge

from prl.conditions.protocols import run_condition
from prl.config import PATHS, ROOT
from prl.lean.verify import VerifyResult, classify_failure
from prl.models import prompts as P


@pytest.fixture(autouse=True)
def prereg5_prompts(monkeypatch):
    monkeypatch.setattr(P, "PATHS", dataclasses.replace(PATHS, prompts=ROOT / "prereg5" / "prompts"))
    P._tmpl.cache_clear()
    yield
    P._tmpl.cache_clear()


class WrongCodeJudge(FakeJudge):
    """Every answer compiles but fails a visible test, so the cascade never switches."""

    def verify(self, fam, cand, mode, *, tests="all", skip_static=False, full_vector=False):
        vr = VerifyResult(mode, True, [], compile_ok=True, visible_pass=False, hidden_pass=None,
                          n_visible_fail=1, test_vector=[False])
        vr.failure_kind = classify_failure(vr)
        return vr


class ModeJudge(ProofStuckJudge):
    def __init__(self):
        self.modes: list[str] = []

    def verify(self, fam, cand, mode, **kw):
        self.modes.append(mode)
        return super().verify(fam, cand, mode, **kw)


def test_without_a_stuck_proof_k_is_exactly_cf():
    gk, gc = FakeGen(succeed_at=None, proof=False), FakeGen(succeed_at=None, proof=False)
    rk = run_condition("K", INST, FAM, "m", 11, CFG, WrongCodeJudge(), gk)
    rc = run_condition("Cf", INST, FAM, "m", 11, CFG, WrongCodeJudge(), gc)
    assert gk.calls == gc.calls  # identical prompts, turn by turn
    assert [a["seed_used"] for a in rk.attempts] == [a["seed_used"] for a in rc.attempts]
    assert {a["phase"] for a in rk.attempts} == {"Cf"}
    assert "phase" not in rc.attempts[0]


def test_switch_happens_once_after_the_first_stuck_proof():
    j = ModeJudge()
    g = FakeGen(succeed_at=None, proof=True)
    rr = run_condition("K", INST, FAM, "m", 11, CFG, j, g)
    assert len(rr.attempts) == 8
    assert [a["phase"] for a in rr.attempts] == ["Cf"] + ["Pf"] * 7
    assert rr.attempts[0]["feedback_kind"] == "cascade_switch"
    assert all(a["feedback_kind"] != "cascade_switch" for a in rr.attempts[1:])
    assert j.modes == ["portfolio"] + ["portfolio_then_model"] * 7
    first = g.calls[0][1]["content"]
    assert "Do NOT write any theorem" in first  # Cf's instructions
    switch = g.calls[1][-1]["content"]
    assert "passes every test" in switch and "a * b < 0" in switch  # the portfolio's stuck goal
    assert "Output exactly two ```lean blocks" in switch
    later = g.calls[1][1]["content"]
    assert "a proof of the theorem" in later  # from turn 2 on, Pf's instructions
    assert "Output the two ```lean blocks again" in g.calls[2][-1]["content"]  # Pf's feedback


def test_k_success_stops_early_like_any_condition():
    rr = run_condition("K", INST, FAM, "m", 11, CFG, FakeJudge(), FakeGen(succeed_at=2, proof=False))
    assert rr.success and rr.success_idx == 1 and len(rr.attempts) == 2


def test_budget_is_shared_across_the_switch():
    g = FakeGen(succeed_at=None, proof=True)
    rr = run_condition("K", INST, FAM, "m", 11, CFG, ProofStuckJudge(), g)
    assert rr.budget.used_gen == 8 and rr.stop_reason == "n_gen"
