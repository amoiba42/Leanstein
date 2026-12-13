"""VeriBench gold file -> family: the specification is copied verbatim and locked, helpers the spec uses are
locked, implementation-only helpers are editable, tests are parsed, and the locked hash ignores the code."""
import pytest

from prl.tasks import regions as R
from prl.tasks import veribench as VB

GOLD = '''import Mathlib
set_option linter.unusedVariables false
/-! # Module doc -/
namespace MyClamp

def lim : Nat := 100

/-- helper used only by the implementation -/
def pick (a b : Nat) : Nat := if a < b then a else b

/-- doc with an example
#eval myClamp 1 2
-/
def myClamp (x hi : Nat) : Nat :=
  pick x hi

example : myClamp 50 100 = 50 := by native_decide
example : myClamp 200 100 = 100 := by native_decide
example : ¬ (myClamp 1 2 = 5) := by native_decide

/-- **Pre‑condition.** -/
def Pre (x hi : Nat) : Prop := hi ≤ lim

def bound_prop (x hi : Nat) : Prop := myClamp x hi ≤ hi

@[simp] theorem bound_thm (x hi : Nat) : bound_prop x hi := by
  unfold bound_prop myClamp pick; split <;> omega

def Post_prop (x hi : Nat) : Prop := bound_prop x hi

theorem correctness_thm (x hi : Nat) (hPre : Pre x hi) : Post_prop x hi := bound_thm x hi

def myClampImp (x hi : Nat) : Nat := Id.run do return min x hi

end MyClamp
'''


@pytest.fixture
def fam():
    return VB.build_family("easy_set__clamp", GOLD, "Clamp x to hi.")


def test_signature_tests_and_regions(fam):
    assert fam.fn == "myClamp" and fam.signature.params == [("x", "Nat"), ("hi", "Nat")]
    assert fam.signature.ret == "Nat"
    assert fam.visible_tests == [{"input_lean": {"x": "50", "hi": "100"}, "expected_lean": "50"},
                                 {"input_lean": {"x": "200", "hi": "100"}, "expected_lean": "100"}]
    assert R.region_text(fam.template, "code").strip() == "pick x hi"
    assert "def pick" in R.region_text(fam.template, "code_aux")          # implementation-only helper: editable
    assert "def lim" in R.region_text(fam.template, "precond_aux")        # used by the spec: locked
    assert "myClamp__Pre" in fam.aux_names and "bound_prop" in fam.aux_names and "lim" in fam.aux_names


def test_spec_is_verbatim_and_proofs_dropped(fam):
    post = R.region_text(fam.template, "postcond_aux")
    assert "def bound_prop (x hi : Nat) : Prop := myClamp x hi ≤ hi" in post
    assert "theorem" not in post and "myClampImp" not in fam.template
    assert "@[reducible, simp]\ndef myClamp__Post_prop (x hi : Nat) : Prop := bound_prop x hi" in post
    assert R.region_text(fam.template, "proof").strip() == "sorry"


def test_locked_hash_ignores_code_and_proof(fam):
    other = R.render(fam.template, {"code": "x", "code_aux": "", "proof": "simp", "proof_aux": ""})
    assert R.locked_hash(other) == fam.locked_hash


def test_gold_proof_is_attached_unchanged(fam):
    g = VB.gold_proof(GOLD, fam)
    assert "theorem bound_thm" in g["proof_aux"] and "theorem myClamp__gold_correctness" in g["proof_aux"]
    assert g["proof"] == "exact myClamp__gold_correctness x hi h_precond"


def test_skips_are_explicit():
    with pytest.raises(VB.Skip):
        VB.build_family("t", GOLD.replace("def Post_prop", "def Postx"), "")
    with pytest.raises(VB.Skip):
        VB.build_family("t", GOLD.replace("(x hi : Nat) : Nat :=\n  pick", "{α : Type} (x hi : Nat) : Nat :=\n  pick"), "")


def test_splits_by_set_are_proportional_disjoint_and_deterministic():
    import importlib.util
    from pathlib import Path
    from types import SimpleNamespace as NS
    spec = importlib.util.spec_from_file_location("mk", Path(__file__).parents[1] / "scripts/veribench/make_splits.py")
    mk = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mk)
    fams = [NS(family_id=f"vb__s{k}__{i}", tier=f"s{k}", eligible=True) for k, n in enumerate([40, 20, 10, 5])
            for i in range(n)] + [NS(family_id="vb__x", tier="s0", eligible=False)]
    a = mk.make_splits_by_set(fams, 15, 0.0, 2026)
    assert a == mk.make_splits_by_set(list(reversed(fams)), 15, 0.0, 2026)
    assert len(a["pilot"]) == 15 and len(a["main"]) == 60 and a["heldout"] == []
    assert sum(x.startswith("vb__s0__") for x in a["pilot"]) == 8   # 15 * 40/75 = 8.0
    assert not set(a["pilot"]) & set(a["main"]) and "vb__x" not in a["pilot"] + a["main"]
