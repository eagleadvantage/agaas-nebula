#!/usr/bin/env python3
"""fp_check -- validate a first-principles derivation ledger.

The ledger is the machine-checkable form of an argument (skill:
skills/first-principles/SKILL.md). Schema (JSON):

{
  "universe": "<the set being reasoned over -- required, non-empty>",
  "axioms": [
    {"id": "A1", "text": "...",
     "class": "physical-law|definition|measured-fact|assumption|convention",
     "falsifiable_by": "<optional but REQUIRED for measured-fact>"}
  ],
  "partitions": [                                  # optional
    {"of": "<what is partitioned>", "cells": ["...", "..."],
     "disjoint_argument": "...", "exhaustive_argument": "..."}
  ],
  "derivations": [
    {"id": "D1", "text": "...", "from": ["A1", "D0", ...],
     "quantifier": "all|some|most|none|exactly-one",
     "justification": "<required when deriving 'all' from 'some'>"}
  ],
  "replacements": [                                # optional
    {"replaces": "Y", "functions": ["f1", "f2"],
     "mapping": {"f1": "how covered", "f2": "UNCOVERED: <why acknowledged>"}}
  ],
  "conclusions": ["D7", ...]                       # ids of final claims
}

Checks (E = hard error -> exit 1; W = warning -> exit 0 but printed):
  E1 universe present and non-empty
  E2 axiom classes valid; measured-fact requires falsifiable_by
  E3 derivation references exist (axioms or earlier derivations)
  E4 derivation graph is a DAG (no cycles)
  E5 every conclusion is grounded (transitively reaches only axioms)
  E6 quantifier slide: 'all' derived exclusively from 'some'/'most'
     premises without a justification
  E7 partitions: >=2 uniquely-named cells + both arguments present
  E8 replacements: every listed function appears in the mapping
  W1 conclusion depends (transitively) on 'assumption'-class axioms ->
     printed as HYPOTHESIS with the assumption list
  W2 replacement mapping entries marked UNCOVERED
"""
from __future__ import annotations

import json
import sys

CLASSES = {"physical-law", "definition", "measured-fact", "assumption", "convention"}
QUANTS = {"all", "some", "most", "none", "exactly-one"}


def check(ledger: dict) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if not str(ledger.get("universe", "")).strip():
        errors.append("E1: universe missing/empty -- declare the set you are reasoning over")

    axioms = {a.get("id"): a for a in ledger.get("axioms", [])}
    for aid, a in axioms.items():
        cls = a.get("class")
        if cls not in CLASSES:
            errors.append(f"E2: axiom {aid}: class {cls!r} not in {sorted(CLASSES)}")
        if cls == "measured-fact" and not str(a.get("falsifiable_by", "")).strip():
            errors.append(f"E2: axiom {aid}: measured-fact requires falsifiable_by")

    derivs = {d.get("id"): d for d in ledger.get("derivations", [])}
    known = set(axioms) | set(derivs)
    for did, d in derivs.items():
        for ref in d.get("from", []):
            if ref not in known:
                errors.append(f"E3: derivation {did} cites unknown id {ref!r}")
        q = d.get("quantifier")
        if q is not None and q not in QUANTS:
            errors.append(f"E3: derivation {did}: quantifier {q!r} not in {sorted(QUANTS)}")

    # E4: DAG (cycle detection over derivations only; axioms are leaves)
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {did: WHITE for did in derivs}

    def visit(did: str, path: list[str]) -> None:
        color[did] = GRAY
        for ref in derivs[did].get("from", []):
            if ref in derivs:
                if color.get(ref) == GRAY:
                    errors.append(f"E4: cycle: {' -> '.join(path + [did, ref])}")
                elif color.get(ref) == WHITE:
                    visit(ref, path + [did])
        color[did] = BLACK

    for did in derivs:
        if color[did] == WHITE:
            visit(did, [])

    # groundedness + assumption taint (memoized transitive closure to axioms)
    ground_cache: dict[str, tuple[bool, frozenset]] = {}

    def ground(node: str, seen: frozenset) -> tuple[bool, frozenset]:
        """(grounded?, assumption axiom ids this node rests on)"""
        if node in axioms:
            a = axioms[node]
            taint = frozenset([node]) if a.get("class") == "assumption" else frozenset()
            return True, taint
        if node in seen:            # cycle already reported by E4
            return False, frozenset()
        if node in ground_cache:
            return ground_cache[node]
        d = derivs.get(node)
        if d is None:
            return False, frozenset()
        froms = d.get("from", [])
        if not froms:
            return False, frozenset()
        ok_all, taints = True, set()
        for ref in froms:
            ok, t = ground(ref, seen | {node})
            ok_all = ok_all and ok
            taints |= t
        ground_cache[node] = (ok_all, frozenset(taints))
        return ground_cache[node]

    conclusions = ledger.get("conclusions", [])
    for cid in conclusions:
        if cid not in derivs and cid not in axioms:
            errors.append(f"E5: conclusion {cid!r} is not a known derivation")
            continue
        ok, taint = ground(cid, frozenset())
        if not ok:
            errors.append(f"E5: conclusion {cid} is not grounded in axioms")
        elif taint:
            warnings.append(f"W1: conclusion {cid} is a HYPOTHESIS -- rests on "
                            f"assumption(s): {sorted(taint)}")

    # E6: quantifier slide
    def quant_of(ref: str) -> str | None:
        if ref in derivs:
            return derivs[ref].get("quantifier")
        return axioms.get(ref, {}).get("quantifier")

    for did, d in derivs.items():
        if d.get("quantifier") == "all":
            qs = [quant_of(r) for r in d.get("from", [])]
            qs = [q for q in qs if q]
            if qs and all(q in ("some", "most") for q in qs) \
                    and not str(d.get("justification", "")).strip():
                errors.append(f"E6: derivation {did}: 'all' derived only from "
                              f"'some/most' premises with no justification (the "
                              f"existential-to-universal slide)")

    # E7: partitions
    for i, p in enumerate(ledger.get("partitions", [])):
        cells = p.get("cells", [])
        if len(cells) < 2 or len(set(cells)) != len(cells):
            errors.append(f"E7: partition[{i}] of {p.get('of')!r}: needs >=2 uniquely named cells")
        for arg in ("disjoint_argument", "exhaustive_argument"):
            if not str(p.get(arg, "")).strip():
                errors.append(f"E7: partition[{i}] of {p.get('of')!r}: missing {arg}")

    # E8 / W2: replacements
    for i, r in enumerate(ledger.get("replacements", [])):
        mapping = r.get("mapping", {})
        for fn in r.get("functions", []):
            if fn not in mapping:
                errors.append(f"E8: replacement of {r.get('replaces')!r}: function "
                              f"{fn!r} not addressed in mapping")
            elif str(mapping[fn]).upper().startswith("UNCOVERED"):
                warnings.append(f"W2: replacement of {r.get('replaces')!r}: function "
                                f"{fn!r} acknowledged UNCOVERED -- the claim is partial")

    return errors, warnings


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    ledger = json.load(open(sys.argv[1]))
    errors, warnings = check(ledger)
    for w in warnings:
        print(f"  {w}")
    for e in errors:
        print(f"  {e}")
    n_c = len(ledger.get("conclusions", []))
    if errors:
        print(f"LEDGER INVALID: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"LEDGER VALID: {n_c} conclusion(s), {len(warnings)} warning(s) "
          f"(warnings are honesty, not failure)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
