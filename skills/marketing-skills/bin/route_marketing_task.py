#!/usr/bin/env python3
"""Route a marketing task to the right Corey Haines domain skill (deterministic).

Grounds the "which marketing capability" decision in tooling instead of prose: scores
the task against every vendored domain's trigger text and returns the best matches +
the path to load. Usage: route_marketing_task.py "write a landing page for storm damage"
"""
from __future__ import annotations
import os, re, sys, json

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.join(HERE, "..", "references", "coreyhaines-marketingskills-skills")
# Standalone deep-implementation skills already in the workspace own these domains;
# the hub routes to them rather than the vendored reference (MECE).
STANDALONE = {"copywriting", "seo-audit", "page-cro", "cold-email", "sales-enablement"}
STOP = set("the a an of to for and or with your you my me i we how do can help when use also "
           "this that on in is it want need get make want some new about".split())

def _domains():
    out = {}
    if not os.path.isdir(SKILLS): return out
    for d in sorted(os.listdir(SKILLS)):
        p = os.path.join(SKILLS, d, "SKILL.md")
        if not os.path.isfile(p): continue
        t = open(p, encoding="utf-8", errors="replace").read().lower()
        m = re.search(r"description:\s*(.+?)(?:\nmetadata:|\n---)", t, re.S)
        out[d] = (m.group(1) if m else "") + " " + d.replace("-", " ")
    return out

def route(task: str, top: int = 3):
    words = [w for w in re.findall(r"[a-z0-9]+", task.lower()) if w not in STOP and len(w) > 2]
    scored = []
    for d, text in _domains().items():
        score = sum(text.count(w) for w in words) + (3 if d.replace("-", " ") in task.lower() else 0)
        if score: scored.append((score, d))
    scored.sort(reverse=True)
    res = []
    for score, d in scored[:top]:
        if d in STANDALONE:
            path, kind = f"skills/{d}/SKILL.md", "standalone"
        else:
            path, kind = f"skills/marketing-skills/references/coreyhaines-marketingskills-skills/{d}/SKILL.md", "reference"
        res.append({"domain": d, "score": score, "kind": kind, "load": path})
    return res

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: route_marketing_task.py <task description>"); sys.exit(2)
    r = route(" ".join(sys.argv[1:]))
    if "--json" in sys.argv: print(json.dumps(r, indent=2)); sys.exit(0)
    if not r: print("no marketing domain matched"); sys.exit(1)
    print("Best marketing domain(s) for this task (read .agents/company-operating-context.md first):")
    for x in r: print(f"  [{x['score']:>2}] {x['domain']:22} ({x['kind']}) -> load {x['load']}")
