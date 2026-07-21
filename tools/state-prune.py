#!/usr/bin/env python3
"""state-prune: bounded retention for the workspace's high-churn state dirs.

Born 2026-07-16: state/dispatch-runs had accumulated 201,872 files (789MB)
and tmp/ held 254 stale PR-monitor sync dirs because nothing ever pruned
them. This runs weekly (launchd, registered in PROCESS-REGISTRY.md) and
enforces retention. It only ever touches the exact paths listed in TARGETS --
never a recursive sweep of state/ or tmp/ as a whole.

Usage:
  state-prune.py            # prune, print a one-line summary per target
  state-prune.py --dry-run  # count only, delete nothing
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import sys
import time

WS = os.environ.get("ASA_WORKSPACE_DIR", os.path.expanduser("~/.openclaw/workspace"))

# (glob under WS, max age days, kind) -- files are unlinked, dirs removed whole
TARGETS = [
    ("state/dispatch-runs/*", 7, "file"),  # ~3.1k no-op tick files/day; 7d keeps ~22k until the n8n source fix lands
    ("tmp/workspace-pr-monitor-sync-pr-*", 7, "dir"),
    ("state/paperclip-archive/*", 180, "file"),  # buried-system relics, long soak
]


def prune(dry_run: bool) -> list[dict]:
    now = time.time()
    results = []
    for pattern, days, kind in TARGETS:
        cutoff = now - days * 86400
        removed = kept = 0
        errors = 0
        for path in glob.glob(os.path.join(WS, pattern)):
            try:
                if os.path.getmtime(path) >= cutoff:
                    kept += 1
                    continue
                if not dry_run:
                    if kind == "dir" and os.path.isdir(path):
                        shutil.rmtree(path)
                    elif os.path.isfile(path):
                        os.unlink(path)
                    else:
                        kept += 1
                        continue
                removed += 1
            except OSError:
                errors += 1
        results.append({"target": pattern, "max_age_days": days,
                        "removed": removed, "kept": kept, "errors": errors})
    return results


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    for r in prune(args.dry_run):
        r["dry_run"] = args.dry_run
        print(json.dumps(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
