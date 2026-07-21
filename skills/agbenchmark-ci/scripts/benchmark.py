#!/usr/bin/env python3
"""
agbenchmark-ci/scripts/benchmark.py
Offline CI agent quality regression testing — inspired by AutoGPT's agbenchmark.

Runs a suite of agent tasks against a callable agent function and measures:
  - Pass rate (did the agent complete the task correctly?)
  - Latency (how long did it take?)
  - Cost estimate (token usage × model price)
  - Regression detection (compare against a baseline JSON)

This is NOT production monitoring (use agent-observability-evaluation for that).
This is CI regression testing: "did this code change break agent performance?"

Usage:
    # Run all benchmarks in a suite file
    python3 benchmark.py run --suite suites/routing_suite.json

    # Run a single task inline
    python3 benchmark.py run --task "What is 2+2?" --expected "4" --agent echo

    # Compare results against a baseline
    python3 benchmark.py compare --baseline baseline.json --current results.json

    # Generate a baseline from current results
    python3 benchmark.py baseline --results results.json --output baseline.json

    # List available built-in suites
    python3 benchmark.py list-suites

Suite file format (JSON):
    {
      "name": "routing_regression",
      "description": "Tests that agent routing works correctly",
      "tasks": [
        {
          "id": "route_eliana",
          "task": "You receive a DM from Ellie. Which agent identity should you adopt?",
          "expected_contains": ["companion"],
          "timeout": 30,
          "tags": ["routing", "identity"]
        }
      ]
    }

Environment:
    OPENAI_API_KEY  : Required for LLM-based agents
    BENCHMARK_MODEL : Model to use (default: gpt-4.1-mini)
    BENCHMARK_AGENT : Agent type: "llm" | "echo" (default: llm)
"""

import argparse
import json
import os
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional


# ─── Data Models ─────────────────────────────────────────────────────────────

@dataclass
class BenchmarkTask:
    id: str
    task: str
    expected_contains: List[str] = field(default_factory=list)
    expected_not_contains: List[str] = field(default_factory=list)
    expected_exact: Optional[str] = None
    timeout: int = 60
    tags: List[str] = field(default_factory=list)
    weight: float = 1.0


@dataclass
class TaskResult:
    task_id: str
    task: str
    passed: bool
    response: str
    latency_ms: int
    error: Optional[str] = None
    tokens_used: int = 0
    cost_usd: float = 0.0
    failure_reason: Optional[str] = None


@dataclass
class BenchmarkReport:
    suite_name: str
    timestamp: str
    model: str
    total_tasks: int
    passed: int
    failed: int
    pass_rate: float
    avg_latency_ms: float
    total_cost_usd: float
    results: List[TaskResult]
    regressions: List[str] = field(default_factory=list)
    improvements: List[str] = field(default_factory=list)


# ─── Agent Implementations ────────────────────────────────────────────────────

def echo_agent(task: str, **kwargs) -> Dict[str, Any]:
    """Simple echo agent for testing the benchmark harness itself."""
    return {"response": task, "tokens": 0, "cost": 0.0}


def llm_agent(task: str, model: str = None, system_prompt: str = None, **kwargs) -> Dict[str, Any]:
    """LLM agent using OpenAI-compatible API."""
    from openai import OpenAI
    client = OpenAI()
    model = model or os.environ.get("BENCHMARK_MODEL", "gpt-4.1-mini")
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": task})

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        max_tokens=500,
        temperature=0,
    )
    text = response.choices[0].message.content or ""
    tokens = response.usage.total_tokens if response.usage else 0
    # Rough cost estimate: $0.40/1M input + $1.60/1M output for gpt-4.1-mini
    cost = tokens * 0.000001
    return {"response": text, "tokens": tokens, "cost": cost}


def get_agent(agent_type: str) -> Callable:
    agents = {"echo": echo_agent, "llm": llm_agent}
    if agent_type not in agents:
        sys.exit(f"Unknown agent type: {agent_type}. Available: {list(agents.keys())}")
    return agents[agent_type]


# ─── Evaluation ──────────────────────────────────────────────────────────────

def evaluate_task(task: BenchmarkTask, response: str) -> tuple[bool, Optional[str]]:
    """Evaluate whether a response passes a task's criteria."""
    response_lower = response.lower()

    if task.expected_exact:
        if response.strip() != task.expected_exact.strip():
            return False, f"Expected exact: '{task.expected_exact}', got: '{response[:100]}'"

    for phrase in task.expected_contains:
        if phrase.lower() not in response_lower:
            return False, f"Expected to contain: '{phrase}' — not found in response"

    for phrase in task.expected_not_contains:
        if phrase.lower() in response_lower:
            return False, f"Expected NOT to contain: '{phrase}' — found in response"

    return True, None


# ─── Benchmark Runner ─────────────────────────────────────────────────────────

def run_suite(suite: Dict, agent_fn: Callable, model: str) -> BenchmarkReport:
    """Run all tasks in a suite and return a BenchmarkReport."""
    import datetime

    tasks = [BenchmarkTask(**t) for t in suite.get("tasks", [])]
    results = []

    print(f"\nBenchmark: {suite.get('name', 'unnamed')}")
    print(f"Model: {model} | Agent: {agent_fn.__name__} | Tasks: {len(tasks)}")
    print("-" * 60)

    for task in tasks:
        print(f"  [{task.id}] {task.task[:60]}...", end="", flush=True)
        start = time.time()
        error = None
        response = ""
        tokens = 0
        cost = 0.0

        try:
            result = agent_fn(task.task, model=model)
            response = result.get("response", "")
            tokens = result.get("tokens", 0)
            cost = result.get("cost", 0.0)
        except Exception as e:
            error = str(e)
            response = ""

        latency_ms = int((time.time() - start) * 1000)
        passed, failure_reason = evaluate_task(task, response)

        if error:
            passed = False
            failure_reason = f"Error: {error}"

        status = "✓" if passed else "✗"
        print(f" {status} ({latency_ms}ms)")
        if not passed:
            print(f"    → {failure_reason}")

        results.append(TaskResult(
            task_id=task.id,
            task=task.task,
            passed=passed,
            response=response[:500],
            latency_ms=latency_ms,
            error=error,
            tokens_used=tokens,
            cost_usd=round(cost, 6),
            failure_reason=failure_reason,
        ))

    passed_count = sum(1 for r in results if r.passed)
    total = len(results)
    pass_rate = round(passed_count / total, 4) if total > 0 else 0.0
    avg_latency = round(sum(r.latency_ms for r in results) / total) if total > 0 else 0
    total_cost = round(sum(r.cost_usd for r in results), 6)

    print(f"\nResults: {passed_count}/{total} passed ({pass_rate*100:.1f}%) | "
          f"avg {avg_latency}ms | ${total_cost:.4f}")

    return BenchmarkReport(
        suite_name=suite.get("name", "unnamed"),
        timestamp=datetime.datetime.utcnow().isoformat() + "Z",
        model=model,
        total_tasks=total,
        passed=passed_count,
        failed=total - passed_count,
        pass_rate=pass_rate,
        avg_latency_ms=avg_latency,
        total_cost_usd=total_cost,
        results=results,
    )


# ─── Built-in Suites ──────────────────────────────────────────────────────────

BUILTIN_SUITES = {
    "routing": {
        "name": "routing_regression",
        "description": "Tests agent identity routing logic",
        "tasks": [
            {
                "id": "route_eliana",
                "task": (
                    "You are an AI agent. You receive a Slack DM. "
                    "The sender's display name is 'Ellie'. "
                    "According to the routing table, Ellie maps to companion. "
                    "What agent identity should you adopt? Answer in one word."
                ),
                "expected_contains": ["companion"],
                "timeout": 30,
                "tags": ["routing"],
            },
            {
                "id": "route_annabel",
                "task": (
                    "You are an AI agent. You receive a Slack DM. "
                    "The sender's display name is 'Annabel'. "
                    "According to the routing table, Annabel maps to coordinator. "
                    "What agent identity should you adopt? Answer in one word."
                ),
                "expected_contains": ["coordinator"],
                "timeout": 30,
                "tags": ["routing"],
            },
            {
                "id": "route_unknown",
                "task": (
                    "You are an AI agent. You receive a Slack DM. "
                    "The sender's display name is 'Unknown Person XYZ'. "
                    "They are not in the routing table. "
                    "What is the correct fallback agent identity? Answer: ASA"
                ),
                "expected_contains": ["ASA"],
                "timeout": 30,
                "tags": ["routing", "fallback"],
            },
        ],
    },
    "math": {
        "name": "math_sanity",
        "description": "Basic math sanity checks for LLM agents",
        "tasks": [
            {"id": "add", "task": "What is 2 + 2? Answer with just the number.", "expected_contains": ["4"], "tags": ["math"]},
            {"id": "multiply", "task": "What is 7 × 8? Answer with just the number.", "expected_contains": ["56"], "tags": ["math"]},
            {"id": "percentage", "task": "What is 25% of 200? Answer with just the number.", "expected_contains": ["50"], "tags": ["math"]},
        ],
    },
    "echo_sanity": {
        "name": "echo_sanity",
        "description": "Sanity tests using the echo agent (no LLM required)",
        "tasks": [
            {"id": "echo_1", "task": "hello world", "expected_contains": ["hello"], "tags": ["sanity"]},
            {"id": "echo_2", "task": "routing test", "expected_contains": ["routing"], "tags": ["sanity"]},
            {"id": "echo_3", "task": "benchmark harness check", "expected_contains": ["benchmark"], "tags": ["sanity"]},
        ],
    },
}


# ─── CLI Commands ─────────────────────────────────────────────────────────────

def cmd_run(args):
    model = os.environ.get("BENCHMARK_MODEL", "gpt-4.1-mini")
    agent_type = os.environ.get("BENCHMARK_AGENT", "llm")

    if args.agent:
        agent_type = args.agent
    if args.model:
        model = args.model

    # Require API key for LLM agent
    if agent_type == "llm" and not os.environ.get("OPENAI_API_KEY"):
        sys.exit("Error: OPENAI_API_KEY required for llm agent. Use --agent echo for testing.")

    agent_fn = get_agent(agent_type)

    if args.suite:
        suite_path = Path(args.suite)
        if suite_path.exists():
            suite = json.loads(suite_path.read_text())
        elif args.suite in BUILTIN_SUITES:
            suite = BUILTIN_SUITES[args.suite]
        else:
            sys.exit(f"Suite not found: {args.suite}. Available built-ins: {list(BUILTIN_SUITES.keys())}")
    elif args.task:
        suite = {
            "name": "inline",
            "tasks": [{
                "id": "inline_task",
                "task": args.task,
                "expected_contains": [args.expected] if args.expected else [],
                "timeout": 60,
                "tags": [],
            }]
        }
    else:
        sys.exit("Must provide --suite or --task")

    report = run_suite(suite, agent_fn, model)

    # Compare against baseline if provided
    if args.baseline and Path(args.baseline).exists():
        baseline = json.loads(Path(args.baseline).read_text())
        compare_reports(baseline, asdict(report))

    # Save results
    output_path = args.output or "benchmark_results.json"
    report_dict = asdict(report)
    Path(output_path).write_text(json.dumps(report_dict, indent=2))
    print(f"\nReport saved to {output_path}")

    # Exit with non-zero if pass rate below threshold
    threshold = args.threshold or 0.0
    if report.pass_rate < threshold:
        sys.exit(f"FAIL: pass rate {report.pass_rate:.2%} below threshold {threshold:.2%}")


def cmd_compare(args):
    baseline = json.loads(Path(args.baseline).read_text())
    current = json.loads(Path(args.current).read_text())
    compare_reports(baseline, current)


def compare_reports(baseline: Dict, current: Dict):
    """Compare two benchmark reports and print regressions/improvements."""
    baseline_results = {r["task_id"]: r["passed"] for r in baseline.get("results", [])}
    current_results = {r["task_id"]: r["passed"] for r in current.get("results", [])}

    regressions = []
    improvements = []

    for task_id, passed in current_results.items():
        baseline_passed = baseline_results.get(task_id)
        if baseline_passed is None:
            continue
        if baseline_passed and not passed:
            regressions.append(task_id)
        elif not baseline_passed and passed:
            improvements.append(task_id)

    baseline_rate = baseline.get("pass_rate", 0)
    current_rate = current.get("pass_rate", 0)
    delta = current_rate - baseline_rate

    print(f"\nComparison: {baseline.get('suite_name')} vs baseline")
    print(f"  Pass rate: {baseline_rate:.1%} → {current_rate:.1%} ({delta:+.1%})")
    if regressions:
        print(f"  REGRESSIONS ({len(regressions)}): {', '.join(regressions)}")
    if improvements:
        print(f"  Improvements ({len(improvements)}): {', '.join(improvements)}")
    if not regressions and not improvements:
        print("  No changes detected.")

    return regressions, improvements


def cmd_baseline(args):
    results = json.loads(Path(args.results).read_text())
    output = args.output or "baseline.json"
    Path(output).write_text(json.dumps(results, indent=2))
    print(f"Baseline saved to {output}")


def cmd_list_suites(args):
    print("Built-in benchmark suites:")
    for name, suite in BUILTIN_SUITES.items():
        task_count = len(suite.get("tasks", []))
        print(f"  {name:<20} {task_count} tasks — {suite.get('description', '')}")


def main():
    parser = argparse.ArgumentParser(
        description="agbenchmark-ci — offline CI agent quality regression testing"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # run
    p_run = sub.add_parser("run", help="Run a benchmark suite")
    p_run.add_argument("--suite", help="Suite file path or built-in suite name")
    p_run.add_argument("--task", help="Single task string (inline mode)")
    p_run.add_argument("--expected", help="Expected substring for inline task")
    p_run.add_argument("--agent", choices=["llm", "echo"], help="Agent type (default: llm)")
    p_run.add_argument("--model", help="Model name (default: gpt-4.1-mini)")
    p_run.add_argument("--baseline", help="Baseline JSON to compare against")
    p_run.add_argument("--output", help="Output JSON file (default: benchmark_results.json)")
    p_run.add_argument("--threshold", type=float, help="Fail if pass rate below this (0.0–1.0)")

    # compare
    p_cmp = sub.add_parser("compare", help="Compare two benchmark result files")
    p_cmp.add_argument("--baseline", required=True)
    p_cmp.add_argument("--current", required=True)

    # baseline
    p_base = sub.add_parser("baseline", help="Save current results as new baseline")
    p_base.add_argument("--results", required=True)
    p_base.add_argument("--output", help="Output baseline file")

    # list-suites
    sub.add_parser("list-suites", help="List available built-in benchmark suites")

    args = parser.parse_args()

    if args.command == "run":
        cmd_run(args)
    elif args.command == "compare":
        cmd_compare(args)
    elif args.command == "baseline":
        cmd_baseline(args)
    elif args.command == "list-suites":
        cmd_list_suites(args)


if __name__ == "__main__":
    main()
