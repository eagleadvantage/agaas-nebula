#!/usr/bin/env python3
"""
think_before_act.py -- Mandatory Pre-computation Scratchpad

Forces agents to write a structured reasoning plan BEFORE executing any
shell command, file write, or external API call. Moves reasoning constraints
from the agent's prompt into the Python runtime.

Usage (from agent):
    python3 ~/.openclaw/workspace/tools/think_before_act.py \
        --goal "Fix the failing test in frontend/auth.test.ts" \
        --action "Run pytest to see current failure" \
        --hypothesis "The test fails because the mock is returning None instead of a dict" \
        --risk "low" \
        --rollback "No file changes -- read-only action"

Returns exit code 0 (proceed) or 1 (blocked -- reasoning incomplete).
Writes scratchpad entry to ~/.openclaw/workspace/state/scratchpad/YYYY-MM-DD.jsonl

Design principle: An agent that cannot articulate WHY it is about to do something
should NOT be allowed to do it. This tool enforces that constraint mechanically.
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

SCRATCHPAD_DIR = Path.home() / ".openclaw" / "workspace" / "state" / "scratchpad"
SCRATCHPAD_DIR.mkdir(parents=True, exist_ok=True)

RISK_LEVELS = {"low", "medium", "high", "critical"}

REQUIRED_FIELDS = ["goal", "action", "hypothesis", "risk"]

RISK_RULES = {
    "critical": {
        "requires_rollback": True,
        "requires_evidence": True,
        "min_hypothesis_words": 20,
        "blocked_actions": ["delete", "drop", "rm -rf", "truncate", "format"],
        "message": "CRITICAL risk requires explicit rollback plan and evidence of prior verification."
    },
    "high": {
        "requires_rollback": True,
        "requires_evidence": False,
        "min_hypothesis_words": 15,
        "blocked_actions": [],
        "message": "HIGH risk requires explicit rollback plan."
    },
    "medium": {
        "requires_rollback": False,
        "requires_evidence": False,
        "min_hypothesis_words": 10,
        "blocked_actions": [],
        "message": "MEDIUM risk -- proceed with caution."
    },
    "low": {
        "requires_rollback": False,
        "requires_evidence": False,
        "min_hypothesis_words": 5,
        "blocked_actions": [],
        "message": "LOW risk -- proceed."
    }
}


def validate_reasoning(args) -> tuple[bool, list[str]]:
    """
    Validates the agent's reasoning. Returns (approved, list_of_failures).
    """
    failures = []
    risk = args.risk.lower()

    if risk not in RISK_LEVELS:
        failures.append(f"Invalid risk level '{risk}'. Must be one of: {', '.join(RISK_LEVELS)}")
        return False, failures

    rules = RISK_RULES[risk]

    # Check hypothesis depth
    hypothesis_words = len(args.hypothesis.split())
    if hypothesis_words < rules["min_hypothesis_words"]:
        failures.append(
            f"Hypothesis too shallow ({hypothesis_words} words). "
            f"Risk level '{risk}' requires at least {rules['min_hypothesis_words']} words. "
            f"Explain WHY you believe this action will help."
        )

    # Check rollback plan for high/critical
    if rules["requires_rollback"] and (not args.rollback or args.rollback.strip().lower() in ["none", "n/a", ""]):
        failures.append(
            f"Risk level '{risk}' requires an explicit rollback plan. "
            f"Provide --rollback with specific steps to undo this action."
        )

    # Check for blocked destructive actions
    action_lower = args.action.lower()
    for blocked in rules["blocked_actions"]:
        if blocked in action_lower:
            failures.append(
                f"Action contains blocked pattern '{blocked}' for risk level '{risk}'. "
                f"Escalate to human review before proceeding."
            )

    # Check evidence for critical
    if rules["requires_evidence"] and (not args.evidence or args.evidence.strip().lower() in ["none", "n/a", ""]):
        failures.append(
            f"Risk level '{risk}' requires --evidence of prior verification. "
            f"What did you observe that confirms this action is correct?"
        )

    # Check for circular reasoning (hypothesis == goal)
    if args.hypothesis.strip().lower() == args.goal.strip().lower():
        failures.append(
            "Hypothesis cannot be identical to the goal. "
            "Explain the ROOT CAUSE, not just restate what you want to achieve."
        )

    # Check for vague hypotheses
    vague_phrases = ["i think", "maybe", "probably", "not sure", "might work", "let's try", "just try"]
    hypothesis_lower = args.hypothesis.lower()
    for phrase in vague_phrases:
        if phrase in hypothesis_lower:
            failures.append(
                f"Hypothesis contains vague phrase '{phrase}'. "
                f"State a specific, testable hypothesis about the root cause."
            )
            break

    return len(failures) == 0, failures


def write_scratchpad_entry(args, approved: bool, failures: list[str]) -> str:
    """Writes the reasoning entry to the daily scratchpad JSONL file."""
    today = datetime.now().strftime("%Y-%m-%d")
    scratchpad_file = SCRATCHPAD_DIR / f"{today}.jsonl"

    entry = {
        "timestamp": datetime.now().isoformat(),
        "approved": approved,
        "goal": args.goal,
        "action": args.action,
        "hypothesis": args.hypothesis,
        "risk": args.risk,
        "rollback": getattr(args, "rollback", None),
        "evidence": getattr(args, "evidence", None),
        "agent": getattr(args, "agent", "unknown"),
        "task_id": getattr(args, "task_id", None),
        "failures": failures
    }

    with open(scratchpad_file, "a") as f:
        f.write(json.dumps(entry) + "\n")

    return str(scratchpad_file)


def print_result(approved: bool, failures: list[str], scratchpad_path: str, args):
    """Prints the result in a format agents can parse."""
    risk = args.risk.lower()
    rules = RISK_RULES.get(risk, RISK_RULES["medium"])

    if approved:
        print(f"✅ THINK_BEFORE_ACT: APPROVED")
        print(f"   Risk: {risk.upper()} -- {rules['message']}")
        print(f"   Goal: {args.goal}")
        print(f"   Hypothesis: {args.hypothesis}")
        print(f"   Scratchpad: {scratchpad_path}")
        print(f"   Proceed with: {args.action}")
    else:
        print(f"🚫 THINK_BEFORE_ACT: BLOCKED")
        print(f"   Risk: {risk.upper()}")
        print(f"   Goal: {args.goal}")
        print(f"   Proposed action: {args.action}")
        print(f"\n   REASONING FAILURES ({len(failures)}):")
        for i, failure in enumerate(failures, 1):
            print(f"   {i}. {failure}")
        print(f"\n   Fix your reasoning and try again. Do NOT proceed without approval.")
        print(f"   Scratchpad: {scratchpad_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Mandatory pre-computation scratchpad. Forces structured reasoning before action.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Low-risk read action
  think_before_act --goal "Find why test fails" --action "cat test.log" \\
    --hypothesis "The log will show the exact assertion error" --risk low

  # High-risk file modification
  think_before_act --goal "Fix auth bug" --action "Edit auth.py line 42" \\
    --hypothesis "Line 42 returns None when user is not found but caller expects dict" \\
    --risk high --rollback "git checkout auth.py"

  # Critical destructive action
  think_before_act --goal "Clean up old sessions" --action "rm old_sessions/*.json" \\
    --hypothesis "Files older than 30 days are archived and safe to delete per retention policy" \\
    --risk critical --rollback "Restore from archive/sessions/" \\
    --evidence "Verified archive contains all files via ls -la archive/sessions/"
"""
    )
    parser.add_argument("--goal", required=True, help="What you are trying to achieve")
    parser.add_argument("--action", required=True, help="The specific action you are about to take")
    parser.add_argument("--hypothesis", required=True, help="WHY you believe this action will help (root cause reasoning)")
    parser.add_argument("--risk", required=True, choices=list(RISK_LEVELS), help="Risk level: low|medium|high|critical")
    parser.add_argument("--rollback", default=None, help="How to undo this action if it fails (required for high/critical)")
    parser.add_argument("--evidence", default=None, help="Prior observation confirming this action is correct (required for critical)")
    parser.add_argument("--agent", default="unknown", help="Agent name for scratchpad attribution")
    parser.add_argument("--task-id", default=None, dest="task_id", help="EPIC or task ID for traceability")

    args = parser.parse_args()

    approved, failures = validate_reasoning(args)
    scratchpad_path = write_scratchpad_entry(args, approved, failures)
    print_result(approved, failures, scratchpad_path, args)

    sys.exit(0 if approved else 1)


if __name__ == "__main__":
    main()
