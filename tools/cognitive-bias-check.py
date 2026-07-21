#!/usr/bin/env python3
"""
cognitive-bias-check.py — Detect cognitive biases in decisions, designs, and processes.

Grounded in:
  - Daniel Kahneman, "Thinking, Fast and Slow" (System 1 vs System 2 biases)
  - Rolf Dobelli, "The Art of Thinking Clearly" (99 cognitive biases)
  - "Introducing Logic: A Graphic Guide" (visual reasoning traps)

Designed for use by repo auditors, work reviewers, and UX/product reviewers.

Usage:
  # Check a decision or design description:
  python3 tools/cognitive-bias-check.py --text "We chose blue because our CEO likes blue."

  # Check a file:
  python3 tools/cognitive-bias-check.py --file /path/to/design-doc.md

  # Pipe from stdin:
  cat ux-spec.md | python3 tools/cognitive-bias-check.py

  # Focus on a specific domain:
  python3 tools/cognitive-bias-check.py --text "..." --domain ux|product|engineering|process|data

  # Get only high-impact biases:
  python3 tools/cognitive-bias-check.py --text "..." --min-impact high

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

SYSTEM_PROMPT = """You are a cognitive bias detector trained in Daniel Kahneman's "Thinking, Fast and Slow", Rolf Dobelli's "The Art of Thinking Clearly", and behavioral economics research.

Your task is to analyze a decision, design, process description, or document for cognitive biases that may be corrupting the reasoning.

BIAS TAXONOMY (check all that apply):

DECISION-MAKING BIASES:
- Sunk Cost Fallacy: Continuing because of past investment, ignoring future value
- Escalation of Commitment: Doubling down on a failing course of action
- Status Quo Bias: Preference for the current state of affairs over change
- Omission Bias: Judging harmful actions as worse than equally harmful inactions
- Ambiguity Aversion: Preferring known risks over unknown risks

PERCEPTION & MEMORY BIASES:
- Confirmation Bias: Seeking/interpreting information to confirm existing beliefs
- Availability Heuristic: Overweighting recent or vivid events
- Anchoring Bias: Over-relying on the first piece of information encountered
- Framing Effect: Being influenced by how information is presented rather than its content
- Hindsight Bias: Believing past events were predictable after they occurred

SOCIAL & AUTHORITY BIASES:
- Halo Effect: Positive impression in one area influences judgment in another
- Authority Bias: Over-trusting the opinion of an authority figure
- Groupthink: Desire for harmony suppresses dissent and critical thinking
- Bandwagon Effect: Adopting beliefs because many others hold them
- In-Group Bias: Favoring members of one's own group

PLANNING & ESTIMATION BIASES:
- Planning Fallacy: Underestimating time, costs, and risks of future actions
- Optimism Bias: Overestimating the probability of positive outcomes
- Overconfidence Effect: Excessive confidence in one's own answers/abilities
- Dunning-Kruger Effect: Low-ability individuals overestimate their competence
- Scope Insensitivity: Failing to scale concern proportionally to the size of a problem

UX & PRODUCT BIASES:
- False Consensus Effect: Overestimating how much others share your preferences
- Curse of Knowledge: Assuming others know what you know
- Survivorship Bias: Focusing on successes while ignoring failures
- IKEA Effect: Overvaluing things you helped create
- Feature Creep Bias: Adding features because you can, not because users need them

For each bias detected, provide:
1. The name and category of the bias
2. The specific evidence in the text
3. The impact level (low/medium/high)
4. A concrete debiasing question or action

Respond in valid JSON with this exact schema:
{
  "domain": "<ux|product|engineering|process|data|unknown>",
  "biases_detected": [
    {
      "name": "<bias name>",
      "category": "<decision|perception|social|planning|ux_product>",
      "definition": "<one-sentence definition>",
      "evidence": "<exact quote or paraphrase from the text exhibiting this bias>",
      "impact": "<low|medium|high>",
      "debiasing_question": "<the question that breaks this bias>",
      "debiasing_action": "<concrete action to take to counteract this bias>"
    }
  ],
  "clean": <true|false>,
  "reasoning_quality": "<rigorous|adequate|compromised|severely_compromised>",
  "dominant_bias_pattern": "<the most pervasive bias pattern, or 'none'>",
  "summary": "<2-3 sentence plain English assessment of the reasoning quality>"
}"""

# ---------------------------------------------------------------------------
# Core functions
# ---------------------------------------------------------------------------

def check_for_biases(text: str, domain: str = "unknown", min_impact: str = "low") -> dict:
    """Run the cognitive bias check against the provided text."""
    client = OpenAI()

    impact_levels = {"low": ["low", "medium", "high"], "medium": ["medium", "high"], "high": ["high"]}
    allowed_impacts = impact_levels.get(min_impact, ["low", "medium", "high"])

    user_content = f"""Analyze this text for cognitive biases.

DOMAIN: {domain}

TEXT TO ANALYZE:
---
{text}
---

Apply the full bias taxonomy. Be specific about the evidence for each bias you detect."""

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

    # Filter by minimum impact
    if min_impact != "low" and "biases_detected" in result:
        result["biases_detected"] = [
            b for b in result["biases_detected"]
            if b.get("impact", "low") in allowed_impacts
        ]
        result["clean"] = len(result["biases_detected"]) == 0

    return result


def print_bias_result(result: dict) -> None:
    """Print a human-readable summary of the bias check result to stderr."""
    w = lambda s: print(textwrap.fill(s, width=80), file=sys.stderr)

    print(f"\n{'='*80}", file=sys.stderr)
    print(f"COGNITIVE BIAS CHECK RESULTS", file=sys.stderr)
    print(f"{'='*80}", file=sys.stderr)

    print(f"\nDomain: {result.get('domain', 'unknown').upper()}", file=sys.stderr)

    quality = result.get("reasoning_quality", "unknown")
    quality_icon = {
        "rigorous": "✅",
        "adequate": "⚠️",
        "compromised": "🔴",
        "severely_compromised": "🚨",
    }.get(quality, "?")
    print(f"Reasoning Quality: {quality_icon} {quality.upper()}", file=sys.stderr)

    dominant = result.get("dominant_bias_pattern", "none")
    if dominant and dominant != "none":
        print(f"Dominant Bias Pattern: {dominant}", file=sys.stderr)

    biases = result.get("biases_detected", [])
    clean = result.get("clean", True)

    if clean:
        print(f"\n✅ No cognitive biases detected.", file=sys.stderr)
    else:
        print(f"\n{'─'*40}", file=sys.stderr)
        print(f"BIASES DETECTED ({len(biases)}):", file=sys.stderr)
        print(f"{'─'*40}", file=sys.stderr)

        impact_icon = {"low": "⚠️ LOW", "medium": "🔴 MEDIUM", "high": "🚨 HIGH"}

        for i, b in enumerate(biases, 1):
            impact = b.get("impact", "low")
            print(f"\n  [{i}] {b.get('name', 'Unknown')} — {impact_icon.get(impact, impact.upper())}", file=sys.stderr)
            print(f"      Category: {b.get('category', 'unknown')}", file=sys.stderr)
            w(f"      Definition: {b.get('definition', '')}")
            w(f"      Evidence: \"{b.get('evidence', '')}\"")
            w(f"      Debiasing Question: {b.get('debiasing_question', '')}")
            w(f"      Action: {b.get('debiasing_action', '')}")

    print(f"\n── SUMMARY ──", file=sys.stderr)
    w(f"  {result.get('summary', '')}")
    print(f"\n{'='*80}\n", file=sys.stderr)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Detect cognitive biases in decisions, designs, and processes.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""
        Examples:
          python3 tools/cognitive-bias-check.py --text "We chose blue because our CEO likes blue."
          python3 tools/cognitive-bias-check.py --file design-doc.md --domain ux
          python3 tools/cognitive-bias-check.py --text "..." --min-impact high
          cat ux-spec.md | python3 tools/cognitive-bias-check.py
        """),
    )
    parser.add_argument("--text", help="The text to analyze.")
    parser.add_argument("--file", help="Path to a file containing the text to analyze.")
    parser.add_argument(
        "--domain",
        choices=["ux", "product", "engineering", "process", "data", "unknown"],
        default="unknown",
        help="The domain of the content being analyzed.",
    )
    parser.add_argument(
        "--min-impact",
        choices=["low", "medium", "high"],
        default="low",
        help="Minimum impact level to report.",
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

    result = check_for_biases(text, args.domain, args.min_impact)

    if not args.json_only:
        print_bias_result(result)

    print(json.dumps(result, indent=2))

    # Exit with non-zero if high-impact biases found
    high_impact = [b for b in result.get("biases_detected", []) if b.get("impact") == "high"]
    return 2 if high_impact else (1 if not result.get("clean", True) else 0)


if __name__ == "__main__":
    sys.exit(main())
