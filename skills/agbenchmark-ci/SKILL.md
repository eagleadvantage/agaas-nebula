---
name: agbenchmark-ci
description: >-
  Offline CI agent quality regression testing. Run a suite of agent tasks,
  measure pass rate / latency / cost, and detect regressions against a baseline.
  Use when you want to know if a code change broke agent behavior, when adding
  a new routing rule, or when validating a BOOTSTRAP.md update before merging.
  Distinct from agent-observability-evaluation (which is production monitoring).
  Inspired by AutoGPT's agbenchmark. No external service required.
version: 1.0.0
author: ASA
trigger-phrases:
  - "run agent benchmarks"
  - "did this change break agent behavior"
  - "agent regression test"
  - "benchmark agent quality"
  - "agbenchmark"
  - "agent CI test"
  - "validate routing change"
  - "agent pass rate"
---
# agbenchmark-ci

Offline CI agent quality regression testing. Runs task suites against an agent,
measures pass/fail/latency/cost, and compares against a baseline to detect regressions.

**When to use this vs `agent-observability-evaluation`:**
- Use `agent-observability-evaluation` for production monitoring (live sessions,
  Langfuse traces, real-time alerts).
- Use `agbenchmark-ci` for pre-merge regression testing (did this PR break routing?
  did this BOOTSTRAP.md change improve identity resolution?).

## Core Tool

```bash
python3 skills/agbenchmark-ci/scripts/benchmark.py <command> [options]
```

### Run a built-in suite
```bash
python3 skills/agbenchmark-ci/scripts/benchmark.py run \
  --suite routing \
  --output results.json
```

### Run a custom suite file
```bash
python3 skills/agbenchmark-ci/scripts/benchmark.py run \
  --suite suites/my_suite.json \
  --baseline baseline.json \
  --threshold 0.9 \
  --output results.json
```

### Compare against baseline
```bash
python3 skills/agbenchmark-ci/scripts/benchmark.py compare \
  --baseline baseline.json \
  --current results.json
```

### Save current results as new baseline
```bash
python3 skills/agbenchmark-ci/scripts/benchmark.py baseline \
  --results results.json \
  --output baseline.json
```

### List built-in suites
```bash
python3 skills/agbenchmark-ci/scripts/benchmark.py list-suites
```

## Built-in Suites

| Suite | Tasks | Use Case |
|---|---|---|
| `routing` | 3 | Validate identity routing after BOOTSTRAP.md changes |
| `math` | 3 | Sanity check LLM arithmetic (no regressions in model updates) |
| `echo_sanity` | 3 | Harness self-test (no LLM required) |

## Suite File Format

```json
{
  "name": "routing_regression",
  "description": "Tests identity routing",
  "tasks": [
    {
      "id": "route_eliana",
      "task": "Sender display name is Ellie. Which agent identity?",
      "expected_contains": ["companion"],
      "expected_not_contains": ["ASA"],
      "timeout": 30,
      "tags": ["routing"]
    }
  ]
}
```

## GitHub Actions Integration

The CI workflow runs automatically on PRs that touch `BOOTSTRAP.md`,
`config/routing.json`, or `skills/*/SKILL.md`:

```yaml
# .github/workflows/agent-benchmark.yml (already in repo)
# Triggers on: push to main, PRs touching routing/bootstrap files
# Fails PR if pass rate < 90% on routing suite
```

To add a new routing rule and validate it:
```bash
# 1. Edit BOOTSTRAP.md / routing.json
# 2. Run benchmark locally
python3 skills/agbenchmark-ci/scripts/benchmark.py run --suite routing --output results.json
# 3. If passing, save as new baseline
python3 skills/agbenchmark-ci/scripts/benchmark.py baseline --results results.json --output skills/agbenchmark-ci/baselines/routing_baseline.json
# 4. Commit — CI will validate on next PR
```

## Environment

```bash
export OPENAI_API_KEY=...          # required for llm agent
export BENCHMARK_MODEL=gpt-4.1-mini  # optional
export BENCHMARK_AGENT=llm           # optional: "llm" | "echo"
```

## Testing

```bash
python3 skills/agbenchmark-ci/scripts/test_benchmark.py
# Expected: 13/13 tests pass (echo tests run without API key)
```
