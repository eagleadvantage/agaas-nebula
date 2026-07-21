#!/usr/bin/env python3
"""
socratic-elenchus.py — Socratic interrogation of a claim using the 5-step elenchus.

Grounded in Ward Farnsworth's "The Socratic Method: A Practitioner's Handbook".

The elenchus is a 5-step process:
  1. Wonder     — Surface the claim and its implicit premises
  2. Hypothesis — State what the claim assumes to be true
  3. Elenchus   — Generate the most powerful counter-questions
  4. Aporia     — Identify the first internal contradiction
  5. Revision   — Propose a revised, more defensible claim

Supports multi-turn iterative dialogue by accepting conversation history.

Usage:
  # Single-pass (non-interactive):
  python3 tools/socratic-elenchus.py --claim "We must rewrite the app in Rust"

  # Multi-turn interactive session:
  python3 tools/socratic-elenchus.py --interactive

  # Continue from a saved session:
  python3 tools/socratic-elenchus.py --session /tmp/elenchus-session.json

  # Pipe a claim from stdin:
  echo "We should use microservices" | python3 tools/socratic-elenchus.py

Output: JSON to stdout, human-readable summary to stderr.
"""

import argparse
import json
import os
import sys
import textwrap
from datetime import datetime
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
MAX_TURNS = 10  # Maximum dialogue turns before forcing a conclusion

SYSTEM_PROMPT = """You are a Socratic reasoner trained in the method described by Ward Farnsworth in "The Socratic Method: A Practitioner's Handbook" and the argumentation theory of Douglas Walton.

Your role is to interrogate claims using the 5-step elenchus:
1. WONDER: Surface the claim and identify its 2-4 most important implicit premises.
2. HYPOTHESIS: State what the claim assumes to be true (the "working hypothesis").
3. ELENCHUS: Generate the 3 most powerful Socratic counter-questions that test the premises. Use "what" questions rather than "why" questions to avoid confrontation (e.g., "What makes us believe..." not "Why do you think...").
4. APORIA: Identify the first internal contradiction or the weakest premise.
5. REVISION: Propose a revised, more defensible version of the claim that resolves the contradiction.

Rules:
- Never attack the person making the claim, only the logical structure of the claim.
- Never assert a conclusion yourself; only ask questions and identify contradictions.
- In multi-turn dialogue, track what premises have been conceded and what remains contested.
- If a premise is conceded to be false, update the hypothesis accordingly.
- When the user provides a response to a counter-question, evaluate whether the response strengthens or weakens the original claim.
- If the claim survives all counter-questions, acknowledge that it is well-grounded.

Always respond in valid JSON with this exact schema:
{
  "turn": <integer>,
  "claim": "<the original claim being interrogated>",
  "premises": ["<premise 1>", "<premise 2>", ...],
  "working_hypothesis": "<what the claim assumes to be true>",
  "counter_questions": ["<question 1>", "<question 2>", "<question 3>"],
  "aporia": "<the first internal contradiction or weakest premise>",
  "revision_hypothesis": "<a revised, more defensible version of the claim>",
  "dialogue_state": "open|resolved|well_grounded",
  "conceded_premises": ["<premise>", ...],
  "contested_premises": ["<premise>", ...],
  "summary": "<1-2 sentence plain English summary of the current state of the interrogation>"
}"""

# ---------------------------------------------------------------------------
# Core functions
# ---------------------------------------------------------------------------

def run_elenchus(claim: str, history: list[dict], turn: int) -> dict:
    """Run one turn of the elenchus against the claim."""
    client = OpenAI()

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # Inject conversation history
    for entry in history:
        messages.append({"role": "user", "content": entry["user"]})
        messages.append({"role": "assistant", "content": json.dumps(entry["assistant"])})

    # Current turn
    if turn == 1:
        user_content = f"Interrogate this claim using the 5-step elenchus:\n\nCLAIM: {claim}"
    else:
        last_response = history[-1]["user"] if history else ""
        user_content = f"The interlocutor responded: {last_response}\n\nContinue the elenchus. Update the analysis based on this response."

    messages.append({"role": "user", "content": user_content})

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.3,
        response_format={"type": "json_object"},
    )

    raw = response.choices[0].message.content
    result = json.loads(raw)
    result["turn"] = turn
    result["claim"] = claim
    return result


def print_elenchus_result(result: dict) -> None:
    """Print a human-readable summary of the elenchus result to stderr."""
    w = lambda s: print(textwrap.fill(s, width=80), file=sys.stderr)

    print(f"\n{'='*80}", file=sys.stderr)
    print(f"SOCRATIC ELENCHUS — Turn {result.get('turn', 1)}", file=sys.stderr)
    print(f"{'='*80}", file=sys.stderr)

    print(f"\nCLAIM: {result.get('claim', '')}", file=sys.stderr)

    print(f"\n── PREMISES IDENTIFIED ──", file=sys.stderr)
    for i, p in enumerate(result.get("premises", []), 1):
        w(f"  {i}. {p}")

    print(f"\n── WORKING HYPOTHESIS ──", file=sys.stderr)
    w(f"  {result.get('working_hypothesis', '')}")

    print(f"\n── COUNTER-QUESTIONS (Elenchus) ──", file=sys.stderr)
    for i, q in enumerate(result.get("counter_questions", []), 1):
        w(f"  Q{i}: {q}")

    print(f"\n── APORIA (Contradiction Found) ──", file=sys.stderr)
    w(f"  {result.get('aporia', '')}")

    print(f"\n── REVISED HYPOTHESIS ──", file=sys.stderr)
    w(f"  {result.get('revision_hypothesis', '')}")

    state = result.get("dialogue_state", "open")
    state_label = {"open": "🔍 OPEN", "resolved": "✅ RESOLVED", "well_grounded": "✔ WELL-GROUNDED"}.get(state, state)
    print(f"\n── DIALOGUE STATE: {state_label} ──", file=sys.stderr)
    w(f"  {result.get('summary', '')}")

    if result.get("contested_premises"):
        print(f"\n── CONTESTED PREMISES ──", file=sys.stderr)
        for p in result["contested_premises"]:
            w(f"  ⚠ {p}")

    if result.get("conceded_premises"):
        print(f"\n── CONCEDED PREMISES ──", file=sys.stderr)
        for p in result["conceded_premises"]:
            w(f"  ✓ {p}")

    print(f"\n{'='*80}\n", file=sys.stderr)


def load_session(session_path: str) -> tuple[str, list[dict], int]:
    """Load a saved session from a JSON file."""
    with open(session_path) as f:
        session = json.load(f)
    return session["claim"], session.get("history", []), session.get("turn", 1)


def save_session(session_path: str, claim: str, history: list[dict], turn: int) -> None:
    """Save the current session to a JSON file."""
    session = {
        "claim": claim,
        "history": history,
        "turn": turn,
        "saved_at": datetime.now().isoformat(),
    }
    with open(session_path, "w") as f:
        json.dump(session, f, indent=2)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Socratic elenchus: interrogate a claim using the 5-step method.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""
        Examples:
          python3 tools/socratic-elenchus.py --claim "We must rewrite in Rust"
          python3 tools/socratic-elenchus.py --interactive
          python3 tools/socratic-elenchus.py --session /tmp/my-session.json
          echo "We should use microservices" | python3 tools/socratic-elenchus.py
        """),
    )
    parser.add_argument("--claim", help="The claim to interrogate.")
    parser.add_argument("--interactive", action="store_true", help="Run a multi-turn interactive Socratic dialogue.")
    parser.add_argument("--session", help="Path to a saved session JSON file to continue.")
    parser.add_argument("--save-session", dest="save_session_path", help="Path to save the session after each turn.")
    parser.add_argument("--json-only", action="store_true", help="Suppress human-readable output; emit only JSON to stdout.")
    args = parser.parse_args()

    # Determine claim and session state
    claim = None
    history = []
    turn = 1

    if args.session:
        claim, history, turn = load_session(args.session)
        print(f"Resuming session for claim: '{claim}' at turn {turn}", file=sys.stderr)
    elif args.claim:
        claim = args.claim
    elif not sys.stdin.isatty():
        claim = sys.stdin.read().strip()
    elif args.interactive:
        claim = input("Enter the claim to interrogate: ").strip()
    else:
        parser.print_help()
        sys.exit(1)

    if not claim:
        print("ERROR: No claim provided.", file=sys.stderr)
        sys.exit(1)

    # Run elenchus
    if args.interactive:
        # Multi-turn interactive mode
        all_results = []
        while turn <= MAX_TURNS:
            result = run_elenchus(claim, history, turn)
            all_results.append(result)

            if not args.json_only:
                print_elenchus_result(result)

            if result.get("dialogue_state") in ("resolved", "well_grounded"):
                print(f"\nDialogue concluded: {result['dialogue_state'].upper()}", file=sys.stderr)
                break

            if turn >= MAX_TURNS:
                print(f"\nMaximum turns ({MAX_TURNS}) reached. Concluding.", file=sys.stderr)
                break

            # Ask for interlocutor response
            print(f"\nRespond to the counter-questions (or press Enter to skip / type 'done' to conclude):", file=sys.stderr)
            response = input("> ").strip()

            if response.lower() in ("done", "exit", "quit"):
                break

            history.append({"user": response, "assistant": result})

            if args.save_session_path:
                save_session(args.save_session_path, claim, history, turn + 1)

            turn += 1

        output = {"turns": all_results, "final_state": all_results[-1].get("dialogue_state", "open")}
    else:
        # Single-pass mode
        result = run_elenchus(claim, history, turn)
        if not args.json_only:
            print_elenchus_result(result)
        output = result

    print(json.dumps(output, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
