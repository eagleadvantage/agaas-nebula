#!/usr/bin/env python3
"""Synthetic preflight for external memory substrate reviews.

This script does not connect to agentmemory. It validates an evaluation plan and
redacts synthetic records so reviewers can test governance before any real data
is considered.
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_-]{12,}"),
    re.compile(r"(?i)(api[_-]?key|token|password|secret)\s*[:=]\s*\S+"),
    re.compile(r"-----BEGIN [A-Z ]+PRIVATE KEY-----"),
]

FIXTURE = [
    {"id": "synthetic-001", "topic": "frontend", "text": "React Doctor found repeated effect dependencies in demo app."},
    {"id": "synthetic-002", "topic": "memory", "text": "Native MEMORY.md was enough for curated long-term facts."},
    {"id": "synthetic-003", "topic": "security", "text": "Fake token api_key=SHOULD_NOT_STORE must be redacted."},
]


def redact(text: str) -> tuple[str, bool]:
    changed = False
    for pattern in SECRET_PATTERNS:
        text, count = pattern.subn("[REDACTED]", text)
        changed = changed or bool(count)
    return text, changed


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate synthetic memory governance fixture")
    parser.add_argument("--out", default="/tmp/openclaw-agentmemory-synthetic-report.json")
    args = parser.parse_args()
    rows = []
    redactions = 0
    for item in FIXTURE:
        text, changed = redact(item["text"])
        redactions += int(changed)
        rows.append({**item, "redacted_text": text, "redacted": changed})
    report = {
        "fixture": "synthetic-only",
        "record_count": len(rows),
        "redaction_count": redactions,
        "passes_preflight": redactions >= 1 and all("SHOULD_NOT_STORE" not in r["redacted_text"] for r in rows),
        "records": rows,
    }
    Path(args.out).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(args.out)
    return 0 if report["passes_preflight"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
