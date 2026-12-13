"""VeriBench (v1.3, Lean 4) gold files -> study task families in the VERINA region layout.

The specification is copied verbatim and locked: the precondition `Pre`, every `*_prop` definition and
`Post_prop` (renamed to `<fn>__Pre` / `<fn>__Post_prop` so they cannot clash with library names). The
property theorems, the correctness proof, the imperative variant and its equivalence theorem are dropped: the
proof is what the study's conditions must produce. Definitions the specification refers to (directly or through
other locked definitions) are locked as well; helper definitions used only by the implementation become the
replaceable `code_aux`, and the main function's body becomes `code`. Unit tests are VeriBench's own single-line
`example : f args = value` checks.

Every family built here is still checked in Lean before use (scripts/veribench/build_families.py): the rendered
template with the reference must compile and the reference must pass every visible test.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from prl.tasks import regions as R
from prl.tasks.verina import Family, Signature

DECL_START = re.compile(
    r"^(?:@\[[^\]]*\]\s*)?(?:(?:private|protected|noncomputable|partial)\s+)*"
    r"(def|theorem|lemma|example|abbrev|structure|inductive|instance|class|opaque|axiom|namespace|end|open|"
    r"section|variable|set_option|#eval|#check|#print|deriving|mutual|attribute)\b")
SUPPORTED_SCALARS = {"Nat", "Int", "Bool", "String", "Char"}


class Skip(Exception):
    """The task cannot be converted faithfully; the message says why."""


@dataclass
class Decl:
    kind: str
    name: str | None
    text: str  # including a preceding doc comment


@dataclass
class Parsed:
    imports: list[str]
    opens: list[str]
    impl: list[Decl]
    tests: list[str]
    spec: list[Decl]
    pre: Decl
    post: Decl
    corr: Decl
    notes: list[str] = field(default_factory=list)


def _strip_block_comments(s: str) -> str:
    """Remove module docs `/-! ... -/` (keep doc comments `/-- -/`, they attach to declarations)."""
    return re.sub(r"/-!.*?-/", "", s, flags=re.S)


def split_decls(body: str) -> list[Decl]:
    """Split Lean source into column-0 commands; a `/-- ... -/` doc comment is attached to the next one."""
    lines = body.split("\n")
    chunks: list[tuple[int, list[str]]] = []
    pending_doc: list[str] = []
    in_doc = False
    for ln in lines:
        if in_doc:
            pending_doc.append(ln)
            if "-/" in ln:
                in_doc = False
            continue
        if ln.startswith("/--"):
            pending_doc = [ln]
            in_doc = "-/" not in ln[3:]
            continue
        if DECL_START.match(ln):
            chunks.append((len(pending_doc), pending_doc + [ln]))
            pending_doc = []
        elif chunks:
            chunks[-1][1].append(ln)
    out = []
    for ndoc, ch in chunks:
        text = "\n".join(ch).rstrip() + "\n"
        head = ch[ndoc]  # the command line itself, never a line inside its doc comment
        m = DECL_START.match(head)
        kind = m.group(1)
        nm = re.match(r"^(?:@\[[^\]]*\]\s*)?(?:(?:private|protected|noncomputable|partial)\s+)*\w+\s+([\w.'!?]+)", head)
        name = nm.group(1) if nm and kind not in ("example", "open", "set_option", "#eval", "#check", "#print") else None
        out.append(Decl(kind, name, text))
    return out


def parse_gold(src: str) -> Parsed:
    src = src.replace("\r\n", "\n")
    imports = re.findall(r"(?m)^import\s+\S+", src)
    body = re.sub(r"(?m)^import\s+\S+\s*\n", "", src)
    body = _strip_block_comments(body)
    decls = split_decls(body)
    kinds = [d.kind for d in decls]
    if "namespace" not in kinds:
        raise Skip("no namespace")
    names = [d.name for d in decls]
    for need in ("Pre", "Post_prop", "correctness_thm"):
        if need not in names:
            raise Skip(f"missing {need}")
    i_pre, i_post, i_corr = names.index("Pre"), names.index("Post_prop"), names.index("correctness_thm")
    if not (i_pre < i_post < i_corr):
        raise Skip("unexpected section order")
    opens = [d.text.strip() for d in decls[:i_pre] if d.kind == "open"]
    impl, tests = [], []
    for d in decls[:i_pre]:
        if d.kind in ("namespace", "open", "set_option", "#eval", "#check", "#print", "end"):
            continue
        if d.kind == "example":
            tests.append(d.text)
            continue
        if d.kind in ("theorem", "lemma"):
            raise Skip("theorem inside the implementation section")
        impl.append(d)
    spec = [d for d in decls[i_pre + 1:i_post] if d.kind in ("def", "abbrev")]
    others = [d for d in decls[i_pre + 1:i_post] if d.kind not in ("def", "abbrev", "theorem", "lemma", "example",
                                                                      "#eval", "#check", "#print", "set_option")]
    if others:
        raise Skip("unexpected declarations in the specification section: " + ",".join(d.kind for d in others))
    return Parsed(imports, opens, impl, tests, spec, decls[i_pre], decls[i_post], decls[i_corr])


# ------------------------------------------------------------------------------------------------ signatures


def _binders(s: str) -> list[tuple[str, str]]:
    """Explicit binders `(a b : T) (c : U)` -> [(a,T),(b,T),(c,U)]; raises Skip on implicit/instance binders."""
    out: list[tuple[str, str]] = []
    i = 0
    s = s.strip()
    while i < len(s):
        c = s[i]
        if c.isspace():
            i += 1
            continue
        if c in "{[⦃":
            raise Skip("implicit or instance binder")
        if c != "(":
            break
        depth, j = 0, i
        while j < len(s):
            if s[j] == "(":
                depth += 1
            elif s[j] == ")":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        inner = s[i + 1:j]
        if ":" not in inner:
            raise Skip("binder without type")
        ns, ty = inner.split(":", 1)
        for n in ns.split():
            out.append((n, " ".join(ty.split())))
        i = j + 1
    return out


def def_signature(text: str, name: str) -> tuple[list[tuple[str, str]], str, str]:
    """(params, return type, body) of `def name (binders) : Ret := body`."""
    t = re.sub(r"^/--.*?-/\s*", "", text, flags=re.S)
    m = re.search(r"(?s)\bdef\s+" + re.escape(name) + r"\b(.*?):=\s*\n?(.*)$", t)
    if not m:
        raise Skip(f"cannot parse def {name} (pattern-matching definition?)")
    head, body = m.group(1), m.group(2)
    depth, k = 0, None
    for idx, ch in enumerate(head):
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        elif ch == ":" and depth == 0:
            k = idx
    if k is None:
        raise Skip(f"no return type on {name}")
    params = _binders(head[:k])
    ret = " ".join(head[k + 1:].split())
    if not params:
        raise Skip("main function has no explicit parameters")
    return params, ret, body


def type_supported(t: str) -> bool:
    toks = re.findall(r"[\w.]+", t)
    allowed = SUPPORTED_SCALARS | {"List", "Array", "Option", "×"}
    return bool(toks) and all(x in allowed for x in toks)


# ------------------------------------------------------------------------------------------------ tests


def _split_top(s: str) -> list[str]:
    """Split an application `f a (b c) "d e" [1, 2]` into top-level tokens."""
    out, cur, depth, q = [], "", 0, None
    for ch in s.strip():
        if q:
            cur += ch
            if ch == q and not cur.endswith("\\" + q):
                q = None
            continue
        if ch in "\"'":
            q = ch
            cur += ch
        elif ch in "([{":
            depth += 1
            cur += ch
        elif ch in ")]}":
            depth -= 1
            cur += ch
        elif ch.isspace() and depth == 0:
            if cur:
                out.append(cur)
                cur = ""
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


def parse_test(text: str, fn: str, params: list[tuple[str, str]]) -> dict | None:
    """`example : fn a b = v := by native_decide` (one line) -> {input_lean, expected_lean}; None otherwise."""
    t = re.sub(r"^/--.*?-/\s*", "", text, flags=re.S).strip()
    m = re.match(r"^example\s*:\s*(.*?)\s*:=\s*by\s+(?:native_decide|decide|rfl)\s*$", t, re.S)
    if not m or "\n" in m.group(1):
        return None
    prop = m.group(1)
    depth, q, eq = 0, None, None
    for i, ch in enumerate(prop):
        if q:
            if ch == q:
                q = None
            continue
        if ch in "\"'":
            q = ch
        elif ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        elif ch == "=" and depth == 0 and prop[i - 1:i + 1] not in ("!=", "<=", ">=", ":=") \
                and prop[i:i + 2] not in ("==",) and prop[i - 1:i + 1] != "==":
            eq = i
            break
    if eq is None:
        return None
    lhs, rhs = prop[:eq].strip(), prop[eq + 1:].strip()
    toks = _split_top(lhs)
    if not toks or toks[0] != fn or len(toks) != len(params) + 1:
        return None
    return {"input_lean": {p: a for (p, _), a in zip(params, toks[1:])}, "expected_lean": rhs}


# ------------------------------------------------------------------------------------------------ build


def _attr(decl_text: str) -> str:
    """Put `@[reducible, simp]` on the `def` line (after any doc comment); an existing attribute list is kept."""
    return re.sub(r"(?m)^(?:@\[[^\]]*\]\s*)?def\s", "@[reducible, simp]\ndef ", decl_text, count=1)


def _refs(text: str, name: str) -> bool:
    clean = re.sub(r"--[^\n]*", "", re.sub(r"/-.*?-/", "", text, flags=re.S))
    return re.search(r"(?<![\w.'])" + re.escape(name) + r"(?![\w'])", clean) is not None


def build_family(task: str, src: str, description: str, *, main_hint: str | None = None) -> Family:
    p = parse_gold(src)
    impl_defs = [d for d in p.impl if d.kind in ("def", "abbrev")]
    if not impl_defs:
        raise Skip("no implementation definition")
    # main function: the implementation definition the unit tests call most (ties: the last one)
    called = {d.name: sum(_refs(t, d.name) for t in p.tests) for d in impl_defs}
    fn = main_hint or max(reversed(impl_defs), key=lambda d: called[d.name]).name
    main = next(d for d in impl_defs if d.name == fn)
    if not called.get(fn):
        raise Skip("no unit test calls the main function")
    params, ret, body = def_signature(main.text, fn)
    if not all(type_supported(t) for _, t in params) or not type_supported(ret):
        raise Skip("unsupported parameter or return type")
    cparams = _binders(re.sub(r"\(\s*\w+\s*:\s*Pre\b[^)]*\)", "", re.search(
        r"(?s)theorem\s+correctness_thm(.*?):\s*Post_prop", p.corr.text).group(1)))
    if [t for _, t in cparams] != [t for _, t in params]:
        raise Skip("correctness theorem binders differ from the main function's parameters")
    # locking: everything the specification mentions (transitively) is locked
    spec_text = p.pre.text + "".join(d.text for d in p.spec) + p.post.text
    others = [d for d in p.impl if d is not main]
    locked: set[str] = set()
    changed = True
    while changed:
        changed = False
        texts = spec_text + "".join(d.text for d in others if d.name in locked)
        for d in others:
            if d.name and d.name not in locked and (d.kind not in ("def", "abbrev") or _refs(texts, d.name)):
                locked.add(d.name)
                changed = True
    if _refs("".join(d.text for d in others if d.name in locked), fn):
        raise Skip("a locked helper calls the main function")
    pre_name, post_name = f"{fn}__Pre", f"{fn}__Post_prop"

    def ren(s: str) -> str:
        s = re.sub(r"(?<![\w.'])Pre(?![\w'])", pre_name, s)
        return re.sub(r"(?<![\w.'])Post_prop(?![\w'])", post_name, s)

    locked_impl = [d for d in others if d.name in locked]
    code_aux = [d for d in others if d.name not in locked]
    # code_aux helpers must not be needed by locked ones (checked above through the closure)
    args = " ".join(n for n, _ in params)
    sig = " ".join(f"({n} : {t})" for n, t in params)
    # Pre and Post_prop get VERINA's own attributes for its pre/postcondition (`@[reducible, simp]`): Lean may
    # unfold them (the hidden-test generator proves preconditions with decide/simp); their meaning is unchanged
    pre_aux = "\n".join(p.opens) + "\n\n" + "\n".join(d.text for d in locked_impl) + "\n" + _attr(ren(p.pre.text))
    post_aux = "\n".join(ren(d.text) for d in p.spec) + "\n" + _attr(ren(p.post.text))
    tmpl = (
        "-- !benchmark @start import type=solution\n" + "\n".join(p.imports) + "\n-- !benchmark @end import\n\n"
        "-- !benchmark @start solution_aux\n\n-- !benchmark @end solution_aux\n\n"
        "-- !benchmark @start precond_aux\n" + pre_aux.strip("\n") + "\n-- !benchmark @end precond_aux\n\n"
        f"@[reducible, simp]\ndef {fn}_precond {sig} : Prop :=\n"
        f"  -- !benchmark @start precond\n  {pre_name} {args}\n  -- !benchmark @end precond\n\n"
        "-- !benchmark @start code_aux\n" + "\n".join(d.text for d in code_aux).strip("\n")
        + "\n-- !benchmark @end code_aux\n\n"
        f"def {fn} {sig} : {ret} :=\n  -- !benchmark @start code\n" + R.normalise_block(body, 2)
        + "  -- !benchmark @end code\n\n"
        "-- !benchmark @start postcond_aux\n" + post_aux.strip("\n") + "\n-- !benchmark @end postcond_aux\n\n"
        f"@[reducible, simp]\ndef {fn}_postcond {sig} (result : {ret}) (h_precond : {fn}_precond {args}) : Prop :=\n"
        f"  -- !benchmark @start postcond\n  {post_name} {args}\n  -- !benchmark @end postcond\n\n"
        "-- !benchmark @start proof_aux\n\n-- !benchmark @end proof_aux\n\n"
        f"theorem {fn}_spec_satisfied {sig} (h_precond : {fn}_precond {args}) :\n"
        f"    {fn}_postcond {args} ({fn} {args}) h_precond := by\n"
        "  -- !benchmark @start proof\n  sorry\n  -- !benchmark @end proof\n"
    )
    tests = [t for t in (parse_test(x, fn, params) for x in p.tests) if t]
    if not tests:
        raise Skip("no single-line equality unit test")
    from prl.tasks.verina import declared_names
    aux: list[str] = []
    for rn in ("solution_aux", "precond_aux", "postcond_aux"):
        aux += declared_names(R.region_text(tmpl, rn))
    return Family(
        family_id="vb__" + task, tier=task.split("__")[0], signature=Signature(fn, params, ret), template=tmpl,
        description=description, visible_tests=tests, theorem_stmt=R.theorem_statement(tmpl, fn),
        header=R.def_header(tmpl, fn), locked_hash=R.locked_hash(tmpl), aux_names=aux,
        flags=[f"tests_dropped:{len(p.tests) - len(tests)}"] if len(tests) < len(p.tests) else [])


def description_from_instruction(md: str, fn_py: str | None = None) -> str:
    """Natural-language description only: the module docstring and the docstrings of the Python functions
    (never their code, which is a correct reference)."""
    m = re.search(r"```python\n(.*?)```", md, re.S)
    if not m:
        return ""
    py = m.group(1)
    docs = re.findall(r'"""(.*?)"""', py, re.S)
    out = [d.strip() for d in docs if d.strip() and not d.strip().lower().startswith("pre:")]
    return "\n\n".join(out)


def gold_proof(src: str, fam: Family) -> dict[str, str]:
    """VeriBench's own proofs, attached to our template: the property theorems and the correctness theorem go to
    `proof_aux` (renamed like the specification), and the locked theorem is closed by applying the gold one.
    Used only to check that the conversion is faithful (the gold proof must still prove our statement)."""
    p = parse_gold(src)
    fn = fam.fn
    names = [d.name for d in split_decls(_strip_block_comments(re.sub(r"(?m)^import\s+\S+\s*\n", "", src)))]
    body = _strip_block_comments(re.sub(r"(?m)^import\s+\S+\s*\n", "", src.replace("\r\n", "\n")))
    decls = split_decls(body)
    i_pre, i_corr = names.index("Pre"), names.index("correctness_thm")
    thms = [d.text for d in decls[i_pre + 1:i_corr] if d.kind in ("theorem", "lemma")]
    corr = p.corr.text.replace("theorem correctness_thm", f"theorem {fn}__gold_correctness", 1)

    def ren(s: str) -> str:
        s = re.sub(r"(?<![\w.'])Pre(?![\w'])", f"{fn}__Pre", s)
        return re.sub(r"(?<![\w.'])Post_prop(?![\w'])", f"{fn}__Post_prop", s)

    args = " ".join(n for n, _ in fam.signature.params)
    return {"proof_aux": ren("\n".join(thms) + "\n" + corr), "proof": f"exact {fn}__gold_correctness {args} h_precond"}
