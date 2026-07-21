#!/usr/bin/env python3
"""Brand-compliance gate for marketing output (Acme Co).

Tooling-grounded brand governance: validates a draft against the canonical
`.agents/company-operating-context.md` (positioning, anti-positioning, voice). HARD-FAILS
on anti-positioning language; WARNS on missing brand-voice proof elements. Reusable by the
social-policy-gate. Usage: brand_compliance_check.py draft.txt  (or - for stdin)
Exit: 0 = pass, 1 = hard violation.
"""
from __future__ import annotations
import os, re, sys

HUB_CANDIDATES = [
    os.path.expanduser("~/.openclaw/workspace/.agents/company-operating-context.md"),
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".agents", "company-operating-context.md"),
]
# SER anti-positioning — derived from the context hub ("NOT the $5k cash-deal storm
# chaser. NOT the Home Depot install referral"). Hard-block: these damage the brand.
ANTI_POSITIONING = [
    r"storm chaser", r"cash deal", r"\$?\s*5k cash",
    # Block the scam PROMISE ("we'll get you a free roof"), not the legitimate service
    # offer -- "free roof inspection/checkup/estimate" is SER's actual CTA and was
    # false-positive blocking real posts (2 lost slots on 2026-07-03).
    r"free roof(?!\s+(?:inspection|check(?:up)?|assessment|evaluation|estimate|quote))",
    r"home depot (install )?referral", r"door[- ]?knock", r"fly[- ]?by[- ]?night",
]
# Compliance hard-blocks (contracting liability): absolute guarantees / fabricated certainty.
CLAIMS_BLOCK = [
    r"never leaks?", r"leak[- ]?proof forever", r"100%\s*(guarantee|leak)", r"lifetime.*no matter what",
    r"guaranteed approval", r"we guarantee.*insurance.*(pay|approve)",
]
# Brand-voice proof elements (WARN if a substantive post has none).
VOICE_PROOF = [r"\b\d+\s*(year|yr)s?\b.*warrant", r"\bwarrant", r"\b\d[\d,]*\s*(sq|square)\b",
               r"shingle", r"photo|video|before.*after", r"insurance|claim|carrier"]

def load_hub():
    for p in HUB_CANDIDATES:
        if os.path.isfile(p): return open(p, encoding="utf-8", errors="replace").read()
    return ""

def check(text: str):
    low = text.lower()
    hard = []
    for pat in ANTI_POSITIONING:
        if re.search(pat, low): hard.append(f"anti-positioning: matches /{pat}/ (SER is NOT this)")
    for pat in CLAIMS_BLOCK:
        if re.search(pat, low): hard.append(f"non-compliant claim: matches /{pat}/ (contracting liability)")
    warns = []
    if len(text.split()) >= 12 and not any(re.search(p, low) for p in VOICE_PROOF):
        warns.append("brand-voice: no proof element (warranty years / sq ft / shingle brand / photo-video / carrier)")
    if not load_hub():
        warns.append("context hub not found — brand rules ran from built-in SER ruleset only")
    return hard, warns

if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "-"
    text = sys.stdin.read() if src == "-" else open(src, encoding="utf-8", errors="replace").read()
    hard, warns = check(text)
    for w in warns: print(f"  WARN: {w}")
    if hard:
        print("  BRAND-COMPLIANCE: FAIL"); [print(f"  BLOCK: {h}") for h in hard]; sys.exit(1)
    print("  BRAND-COMPLIANCE: PASS"); sys.exit(0)
