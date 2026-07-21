#!/usr/bin/env python3
"""
fallacy-scan.py — Scan a text block for logical fallacies.

Grounded in:
  - T. Edward Damer, "Attacking Faulty Reasoning" (60+ fallacy taxonomy)
  - Anthony Weston, "A Rulebook for Arguments" (7 argument types)
  - Douglas Walton, "Argumentation Schemes" (critical questions per scheme)

Classifies the argument type, detects fallacies, and returns structured JSON.

Usage:
  # Scan a string directly:
  python3 tools/fallacy-scan.py --text "We should use React because everyone uses it."

  # Scan a file:
  python3 tools/fallacy-scan.py --file /path/to/requirement.md

  # Pipe from stdin:
  cat pr-description.md | python3 tools/fallacy-scan.py

  # Set minimum severity threshold (1-3):
  python3 tools/fallacy-scan.py --text "..." --min-severity 2

  # Scan with specific target type for context-aware analysis:
  python3 tools/fallacy-scan.py --text "..." --target-type requirement|architecture|ux|code|process

Output: JSON to stdout, human-readable summary to stderr.
"""

import argparse
import json
import os
import sys
import textwrap
from pathlib import Path

try:
    from openai import OpenAI
except ImportError:
    print("ERROR: openai package not installed. Run: sudo pip3 install openai", file=sys.stderr)
    sys.exit(1)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
MODEL = "gpt-4.1-mini"

SYSTEM_PROMPT = """You are a logical fallacy detector trained in:
- T. Edward Damer's "Attacking Faulty Reasoning" (60+ fallacy taxonomy)
- Anthony Weston's "A Rulebook for Arguments" (7 argument types)
- Douglas Walton's "Argumentation Schemes" (critical questions per scheme)

Your task is to analyze a text block for logical fallacies and argument structure errors.

STEP 1 — ARGUMENT CLASSIFICATION:
Identify which of Weston's 7 argument types are present:
1. Argument from Example — uses specific cases to support a general claim
2. Argument from Analogy — compares two situations to transfer a conclusion
3. Argument from Authority — cites an expert or authority to support a claim
4. Argument from Cause — claims one event causes another
5. Deductive Argument — derives a conclusion from premises using formal logic
6. Inductive Argument — draws a general conclusion from multiple specific observations
7. Argument from Consequences — argues for/against an action based on its outcomes

STEP 2 — FALLACY DETECTION:
For each argument found, apply the relevant rules from Damer's taxonomy. Check for:

FORMAL FALLACIES (structural errors):
- Affirming the Consequent: If A→B, B is true, therefore A is true
- Denying the Antecedent: If A→B, A is false, therefore B is false
- Base Rate Fallacy: Ignoring prior probabilities
- False Dilemma: Only two options presented when more exist
- Circular Reasoning: Premise assumes the conclusion

FALLACIES OF RELEVANCE:
- Ad Hominem: Attacking the person, not the argument
- Appeal to Authority: Accepting a claim solely because an authority endorses it
- Bandwagon (Ad Populum): Something is true/good because many people do it
- Appeal to Tradition: Something is right because it has always been done that way
- Red Herring: Introducing an irrelevant topic to divert attention
- Straw Man: Misrepresenting an opponent's argument to make it easier to attack

FALLACIES OF UNACCEPTABLE PREMISES:
- Begging the Question: Premise assumes the truth of the conclusion
- Slippery Slope: Small first step will inevitably lead to extreme negative outcomes
- False Cause (Post Hoc): A happened before B, therefore A caused B
- Hasty Generalization: Drawing broad conclusions from insufficient data
- Cherry Picking: Selecting only data that supports the conclusion

COGNITIVE BIASES (Kahneman):
- Sunk Cost Fallacy: Continuing because of past investment
- Confirmation Bias: Only seeking data that confirms existing beliefs
- Anchoring Bias: Over-relying on the first piece of information
- Halo Effect: Positive impression in one area influences another
- Planning Fallacy: Underestimating time, costs, and risks

STEP 3 — SEVERITY RATING:
Rate each fallacy 1-3:
- 1 (Low): Weakens the argument but doesn't invalidate it
- 2 (Medium): Significantly undermines the argument's validity
- 3 (High): The argument cannot stand if this fallacy is present

Respond in valid JSON with this exact schema:
{
  "target_type": "<requirement|architecture|ux|code|process|unknown>",
  "argument_types_found": ["<type>", ...],
  "fallacies_detected": [
    {
      "name": "<fallacy name>",
      "category": "<formal|relevance|unacceptable_premise|cognitive_bias>",
      "definition": "<one-sentence definition>",
      "evidence": "<exact quote or paraphrase from the text that exhibits this fallacy>",
      "severity": <1|2|3>,
      "counter_question": "<the Socratic question that exposes this fallacy>"
    }
  ],
  "clean": <true|false>,
  "overall_argument_strength": "<strong|moderate|weak|invalid>",
  "summary": "<2-3 sentence plain English assessment of the argument's logical quality>"
}"""

# ---------------------------------------------------------------------------
# Core functions
# ---------------------------------------------------------------------------

def scan_for_fallacies(text: str, target_type: str = "unknown", min_severity: int = 1) -> dict:
    """Run the fallacy scan against the provided text."""
    client = OpenAI()

    user_content = f"""Analyze this text for logical fallacies.

TARGET TYPE: {target_type}

TEXT TO ANALYZE:
---
{text}
---

Apply all three steps: argument classification, fallacy detection, and severity rating."""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
        temperature=0.2,
        response_format={"type": "json_object"},
    )

    result = json.loads(response.choices[0].message.content)

    # Filter by minimum severity
    if min_severity > 1 and "fallacies_detected" in result:
        result["fallacies_detected"] = [
            f for f in result["fallacies_detected"]
            if f.get("severity", 1) >= min_severity
        ]
        result["clean"] = len(result["fallacies_detected"]) == 0

    return result


def print_scan_result(result: dict, text: str) -> None:
    """Print a human-readable summary of the scan result to stderr."""
    w = lambda s: print(textwrap.fill(s, width=80), file=sys.stderr)

    print(f"\n{'='*80}", file=sys.stderr)
    print(f"FALLACY SCAN RESULTS", file=sys.stderr)
    print(f"{'='*80}", file=sys.stderr)

    print(f"\nTarget Type: {result.get('target_type', 'unknown').upper()}", file=sys.stderr)
    print(f"Argument Types Found: {', '.join(result.get('argument_types_found', ['none identified']))}", file=sys.stderr)

    fallacies = result.get("fallacies_detected", [])
    clean = result.get("clean", True)
    strength = result.get("overall_argument_strength", "unknown")

    strength_icon = {"strong": "✅", "moderate": "⚠️", "weak": "❌", "invalid": "🚫"}.get(strength, "?")
    print(f"\nOverall Argument Strength: {strength_icon} {strength.upper()}", file=sys.stderr)

    if clean:
        print(f"\n✅ No logical fallacies detected.", file=sys.stderr)
    else:
        print(f"\n{'─'*40}", file=sys.stderr)
        print(f"FALLACIES DETECTED ({len(fallacies)}):", file=sys.stderr)
        print(f"{'─'*40}", file=sys.stderr)

        severity_icon = {1: "⚠️ LOW", 2: "🔴 MEDIUM", 3: "🚨 HIGH"}

        for i, f in enumerate(fallacies, 1):
            sev = f.get("severity", 1)
            print(f"\n  [{i}] {f.get('name', 'Unknown')} — {severity_icon.get(sev, str(sev))}", file=sys.stderr)
            print(f"      Category: {f.get('category', 'unknown')}", file=sys.stderr)
            w(f"      Definition: {f.get('definition', '')}")
            w(f"      Evidence: \"{f.get('evidence', '')}\"")
            w(f"      Counter-Question: {f.get('counter_question', '')}")

    print(f"\n── SUMMARY ──", file=sys.stderr)
    w(f"  {result.get('summary', '')}")
    print(f"\n{'='*80}\n", file=sys.stderr)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Scan text for logical fallacies using Damer, Weston, and Walton frameworks.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""
        Examples:
          python3 tools/fallacy-scan.py --text "We should use React because everyone uses it."
          python3 tools/fallacy-scan.py --file requirement.md --target-type requirement
          python3 tools/fallacy-scan.py --text "..." --min-severity 2
          cat pr-description.md | python3 tools/fallacy-scan.py
        """),
    )
    parser.add_argument("--text", help="The text to scan.")
    parser.add_argument("--file", help="Path to a file containing the text to scan.")
    parser.add_argument(
        "--target-type",
        choices=["requirement", "architecture", "ux", "code", "process", "unknown"],
        default="unknown",
        help="The type of content being scanned (for context-aware analysis).",
    )
    parser.add_argument(
        "--min-severity",
        type=int,
        choices=[1, 2, 3],
        default=1,
        help="Minimum severity level to report (1=all, 2=medium+, 3=high only).",
    )
    parser.add_argument("--json-only", action="store_true", help="Suppress human-readable output; emit only JSON to stdout.")
    args = parser.parse_args()

    # Determine input text
    text = None
    if args.text:
        text = args.text
    elif args.file:
        text = Path(args.file).read_text()
    elif not sys.stdin.isatty():
        text = sys.stdin.read().strip()
    else:
        parser.print_help()
        sys.exit(1)

    if not text:
        print("ERROR: No text provided.", file=sys.stderr)
        sys.exit(1)

    result = scan_for_fallacies(text, args.target_type, args.min_severity)

    if not args.json_only:
        print_scan_result(result, text)

    print(json.dumps(result, indent=2))

    # Exit with non-zero if high-severity fallacies found
    high_severity = [f for f in result.get("fallacies_detected", []) if f.get("severity", 1) >= 3]
    return 2 if high_severity else (1 if not result.get("clean", True) else 0)


if __name__ == "__main__":
    sys.exit(main())
