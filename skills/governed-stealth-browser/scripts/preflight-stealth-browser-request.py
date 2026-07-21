#!/usr/bin/env python3
"""Validate a stealth-browser request JSON against workspace gates."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

REQUIRED_TRUE = ["explicit_user_approval", "prohibited_use_checked", "local_only_debug_port"]
REQUIRED_TEXT = ["target_domain", "purpose", "authorization_basis", "logging_path", "rollback_method"]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("request_json")
    args = parser.parse_args()
    data = json.loads(Path(args.request_json).read_text(encoding="utf-8"))
    errors = []
    for key in REQUIRED_TEXT:
        if not str(data.get(key, "")).strip():
            errors.append(f"missing text field: {key}")
    for key in REQUIRED_TRUE:
        if data.get(key) is not True:
            errors.append(f"required boolean true: {key}")
    verdict = {"approved_for_review": not errors, "errors": errors}
    print(json.dumps(verdict, indent=2))
    return 0 if not errors else 1

if __name__ == "__main__":
    raise SystemExit(main())
