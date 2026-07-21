#!/usr/bin/env python3
"""
Detect duplicate skill directory names across the OpenClaw workspace and
Hermes skill trees.

Recurring problem: skill names like 'apple', 'github', 'skills' exist in both
trees, violating the MECE principle (see skill-creator/references/mece-principle.md)
and causing ambiguous skill resolution at routing time.

Usage:
    python3 detect-duplicate-skills.py \
        --openclaw-skills ~/.openclaw/workspace/skills \
        --hermes-skills ~/.hermes/skills

Exits 0 if no duplicates found, 1 if duplicates are detected (so this can be
wired into the routine audit workflow or pre-commit-check.py).
"""
import argparse
import os
import sys
import json
from collections import defaultdict


def list_skill_dirs(path):
    """Return set of subdirectory names that look like skill dirs (contain SKILL.md)."""
    names = set()
    if not os.path.isdir(path):
        return names
    for entry in sorted(os.listdir(path)):
        full = os.path.join(path, entry)
        if os.path.isdir(full) and os.path.isfile(os.path.join(full, "SKILL.md")):
            names.add(entry)
    return names


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--openclaw-skills",
        default=os.path.expanduser("~/.openclaw/workspace/skills"),
        help="Path to OpenClaw workspace skills directory",
    )
    parser.add_argument(
        "--hermes-skills",
        default=os.path.expanduser("~/.hermes/skills"),
        help="Path to Hermes skills directory",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON report instead of plain text",
    )
    args = parser.parse_args()

    openclaw_names = list_skill_dirs(args.openclaw_skills)
    hermes_names = list_skill_dirs(args.hermes_skills)

    duplicates = sorted(openclaw_names & hermes_names)

    report = {
        "openclaw_skills_path": args.openclaw_skills,
        "hermes_skills_path": args.hermes_skills,
        "openclaw_skill_count": len(openclaw_names),
        "hermes_skill_count": len(hermes_names),
        "duplicate_count": len(duplicates),
        "duplicates": duplicates,
    }

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"OpenClaw skills scanned: {len(openclaw_names)} ({args.openclaw_skills})")
        print(f"Hermes skills scanned:   {len(hermes_names)} ({args.hermes_skills})")
        if duplicates:
            print(f"\nFound {len(duplicates)} duplicate skill name(s) across both trees:")
            for name in duplicates:
                print(f"  - {name}")
            print(
                "\nResolve per MECE doctrine: rename or merge one of the conflicting "
                "skills, and record the resolution in a move-manifest per "
                "references/archive-doctrine.md."
            )
        else:
            print("\nNo duplicate skill names found.")

    sys.exit(1 if duplicates else 0)


if __name__ == "__main__":
    main()
