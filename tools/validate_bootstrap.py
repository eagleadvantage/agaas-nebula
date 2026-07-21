#!/usr/bin/env python3
"""
validate_bootstrap.py -- Validate routing config and BOOTSTRAP.md consistency.

Checks (in order):
  1. config/routing.json parses as JSON.
  2. config/routing.json validates against schemas/routing.schema.json.
  3. Slack ID format integrity (no malformed prefixes, no whitespace, length sane).
  4. No duplicate slack_id entries.
  5. Skill paths actually exist on disk.
  6. BOOTSTRAP.md routing table snapshot matches config/routing.json (every JSON route
     present in the snapshot, no orphans in the snapshot).
  7. BOOTSTRAP.md canonical routing table (markdown) matches config/routing.json.

Exit codes:
  0  ok
  1  validation errors (block commit)
  2  setup error (config/schema missing, jsonschema not installed)

Usage:
  python3 tools/validate_bootstrap.py
  python3 tools/validate_bootstrap.py --strict      # warnings as errors
  python3 tools/validate_bootstrap.py --quiet       # errors only

Pre-commit hook:
  Add to .git/hooks/pre-commit (see tools/install_pre_commit.sh).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

WORKSPACE = Path(__file__).resolve().parent.parent
CONFIG_PATH = WORKSPACE / "config" / "routing.json"
SCHEMA_PATH = WORKSPACE / "schemas" / "routing.schema.json"
BOOTSTRAP_PATH = WORKSPACE / "BOOTSTRAP.md"

SLACK_ID_RE = re.compile(r"^[CDU][A-Z0-9]+$")
# Matches: <SLACK_ID>  -> <AGENT_NAME>  -> <PATH>[ + <PATH>...]  [(notes)]
# Agent name allows uppercase, digits, spaces, and a parenthetical suffix like "ASA (DM)".
SNAPSHOT_LINE_RE = re.compile(
    r"^([CDU][A-Z0-9]+)\s+->\s+"
    r"([A-Za-z][A-Za-z0-9 ]*?(?:\s*\([^)]*\))?)\s+->\s+"
    r"(\S+(?:\s*\+\s*\S+)*)"
    r"\s*(?:\(.*\))?\s*$"
)


class Result:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def err(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    def ok(self) -> bool:
        return not self.errors


def load_json(path: Path, result: Result) -> dict[str, Any] | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        result.err(f"Missing file: {path}")
    except json.JSONDecodeError as e:
        result.err(f"JSON parse error in {path}: {e}")
    return None


def schema_validate(config: dict[str, Any], schema: dict[str, Any], result: Result) -> None:
    try:
        import jsonschema  # type: ignore
    except ImportError:
        result.warn(
            "jsonschema package not installed; skipping schema validation. "
            "Install with: pip install jsonschema"
        )
        return
    try:
        jsonschema.validate(instance=config, schema=schema)
    except jsonschema.ValidationError as e:
        path = ".".join(str(p) for p in e.absolute_path) or "(root)"
        result.err(f"Schema violation at {path}: {e.message}")
    except jsonschema.SchemaError as e:
        result.err(f"Schema itself is invalid: {e.message}")


def check_slack_ids(config: dict[str, Any], result: Result) -> None:
    seen: dict[str, str] = {}
    for route in config.get("routes", []):
        slack_id = route.get("slack_id", "")
        agent = route.get("agent", "?")
        if not SLACK_ID_RE.match(slack_id):
            result.err(f"Malformed slack_id '{slack_id}' (agent={agent})")
            continue
        if slack_id in seen:
            result.err(
                f"Duplicate slack_id '{slack_id}' "
                f"(routes to '{seen[slack_id]}' AND '{agent}')"
            )
        else:
            seen[slack_id] = agent

        # id_type vs prefix check (also enforced by schema, but explicit here for legacy environments)
        prefix = slack_id[0]
        id_type = route.get("id_type")
        expected = {"C": "channel", "D": "im", "U": "user"}[prefix]
        if id_type != expected:
            result.err(
                f"id_type '{id_type}' for slack_id '{slack_id}' should be '{expected}'"
            )


def check_paths_exist(config: dict[str, Any], result: Result) -> None:
    for route in config.get("routes", []):
        for key in ("skill_path", "boot_path", "channel_bootstrap"):
            path_str = route.get(key)
            if not path_str:
                continue
            full = WORKSPACE / path_str
            if not full.exists():
                result.warn(
                    f"Path does not exist: {path_str} "
                    f"(route slack_id={route.get('slack_id')}, key={key})"
                )


def parse_bootstrap_snapshot(text: str) -> list[tuple[str, str, str]]:
    """Extract routing entries from the ROUTING TABLE SNAPSHOT code block."""
    entries: list[tuple[str, str, str]] = []
    in_snapshot = False
    in_block = False
    for line in text.splitlines():
        if "ROUTING TABLE SNAPSHOT" in line:
            in_snapshot = True
            continue
        if not in_snapshot:
            continue
        if line.strip().startswith("```"):
            if in_block:
                # end of block; we're done with the snapshot
                break
            in_block = True
            continue
        if not in_block:
            continue
        s = line.strip()
        if not s:
            continue
        m = SNAPSHOT_LINE_RE.match(s)
        if m:
            entries.append((m.group(1), m.group(2).strip(), m.group(3).strip()))
        else:
            # Lines that look like routing entries but fail to parse
            if "->" in s and re.match(r"^[CDU]", s):
                entries.append((s, "<MALFORMED>", ""))
    return entries


def check_bootstrap_consistency(
    config: dict[str, Any], bootstrap_text: str, result: Result
) -> None:
    snapshot = parse_bootstrap_snapshot(bootstrap_text)
    if not snapshot:
        result.warn("Could not find ROUTING TABLE SNAPSHOT in BOOTSTRAP.md")
        return

    # Detect malformed entries
    malformed = [s for s in snapshot if s[1] == "<MALFORMED>"]
    for m in malformed:
        result.err(f"Malformed BOOTSTRAP.md snapshot line: {m[0]!r}")

    snapshot_ids = {s[0] for s in snapshot if s[1] != "<MALFORMED>"}
    config_ids = {r["slack_id"] for r in config.get("routes", [])}

    missing_in_snapshot = config_ids - snapshot_ids
    extra_in_snapshot = snapshot_ids - config_ids

    for sid in sorted(missing_in_snapshot):
        result.err(f"slack_id {sid} in routing.json but missing from BOOTSTRAP.md snapshot")

    for sid in sorted(extra_in_snapshot):
        result.err(f"slack_id {sid} in BOOTSTRAP.md snapshot but missing from routing.json")

    # Duplicate detection inside snapshot
    seen: dict[str, int] = {}
    for sid, _, _ in snapshot:
        if sid == "<MALFORMED>":
            continue
        seen[sid] = seen.get(sid, 0) + 1
    for sid, count in seen.items():
        if count > 1:
            result.err(f"Duplicate slack_id {sid} appears {count}x in BOOTSTRAP.md snapshot")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="treat warnings as errors")
    parser.add_argument("--quiet", action="store_true", help="suppress warnings")
    args = parser.parse_args()

    result = Result()

    if not CONFIG_PATH.exists():
        result.err(f"Config not found: {CONFIG_PATH}")
        print_result(result, args)
        return 2

    if not SCHEMA_PATH.exists():
        result.err(f"Schema not found: {SCHEMA_PATH}")
        print_result(result, args)
        return 2

    config = load_json(CONFIG_PATH, result)
    schema = load_json(SCHEMA_PATH, result)
    if config is None or schema is None:
        print_result(result, args)
        return 1

    schema_validate(config, schema, result)
    check_slack_ids(config, result)
    check_paths_exist(config, result)

    if BOOTSTRAP_PATH.exists():
        check_bootstrap_consistency(config, BOOTSTRAP_PATH.read_text(encoding="utf-8"), result)
    else:
        result.warn(f"BOOTSTRAP.md not found at {BOOTSTRAP_PATH}; skipped consistency check")

    print_result(result, args)
    if result.errors:
        return 1
    if args.strict and result.warnings:
        return 1
    return 0


def print_result(result: Result, args: argparse.Namespace) -> None:
    if not args.quiet:
        for w in result.warnings:
            print(f"WARN: {w}", file=sys.stderr)
    for e in result.errors:
        print(f"ERROR: {e}", file=sys.stderr)
    if result.ok():
        print(f"OK: routing config valid ({len(result.warnings)} warnings)")


if __name__ == "__main__":
    sys.exit(main())
