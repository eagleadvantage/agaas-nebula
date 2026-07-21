---
name: swarms-orchestration
description: >-
  Production multi-agent topology patterns: sequential pipelines, concurrent
  parallel execution, hierarchical director/worker decomposition, spreadsheet
  fan-out for batch processing, and mixture-of-agents ensemble voting.
  Use when deer-flow is too heavy, when you need a specific topology as a
  reusable code primitive, or when orchestrating 2-10 agents on a well-defined
  task structure. Powered by the Swarms framework (kyegomez/swarms).
version: 1.0.0
author: ASA
trigger-phrases:
  - "run agents in parallel"
  - "sequential agent pipeline"
  - "director and worker agents"
  - "batch process with agents"
  - "ensemble agent voting"
  - "swarms topology"
  - "multi-agent topology"
  - "fan-out agent"
  - "mixture of agents"
---
# Swarms Orchestration

Five production multi-agent topologies as reusable code primitives.

**When to use this vs `deer-flow`:**
- Use `deer-flow` for long-horizon tasks requiring persistent memory, LangGraph
  state machines, and complex tool use across many steps.
- Use `swarms-orchestration` for well-defined, short-horizon tasks where you know
  the topology upfront (e.g., "3 agents in parallel", "director + 4 workers").

## Topology Selection Guide

| Topology | Use When | Example |
|---|---|---|
| `sequential` | Multi-step pipeline where each step builds on the last | research → draft → review |
| `concurrent` | Same task, multiple perspectives, speed matters | 3 analysts evaluate a lead |
| `hierarchical` | Complex task needs decomposition by a director | PM breaks project into subtasks |
| `spreadsheet` | Batch: same agent processes N rows of a CSV | Score 1000 leads |
| `mixture` | High-stakes decision requiring consensus | Should we enter this market? |

## Core Tool

```bash
python3 skills/swarms-orchestration/scripts/orchestrate.py <topology> [options]
```

### Sequential
```bash
python3 skills/swarms-orchestration/scripts/orchestrate.py sequential \
  --agents "Researcher,Writer,Editor" \
  --task "Write a market analysis for the-city contracting Q2 2026" \
  --output result.json
```

### Concurrent
```bash
python3 skills/swarms-orchestration/scripts/orchestrate.py concurrent \
  --agents "Analyst,Critic,Strategist" \
  --task "Evaluate this lead: 3yr weather damage, 15yr roof, \$350k equity" \
  --output result.json
```

### Hierarchical
```bash
python3 skills/swarms-orchestration/scripts/orchestrate.py hierarchical \
  --director "Project Manager" \
  --agents "Researcher,Analyst,Writer" \
  --task "Produce a competitive analysis for Eagle Advantage" \
  --output result.json
```

### Spreadsheet (batch)
```bash
python3 skills/swarms-orchestration/scripts/orchestrate.py spreadsheet \
  --agent "Lead Scorer" \
  --input leads.csv \
  --output scored_leads.csv \
  --task-template "Score this contracting lead and give a 1-10 priority: {row}"
```

### Mixture (ensemble)
```bash
python3 skills/swarms-orchestration/scripts/orchestrate.py mixture \
  --agents "Analyst,Strategist,Critic" \
  --task "Should Eagle Advantage target zip code 77084 this quarter?" \
  --output decision.json
```

## Environment

```bash
export OPENAI_API_KEY=...
export SWARMS_MODEL=gpt-4.1-mini   # optional, default: gpt-4.1-mini
```

## Output Format

All topologies produce a JSON file:
```json
{
  "topology": "sequential",
  "agents": ["Researcher", "Writer", "Editor"],
  "task": "...",
  "result": "Final synthesized output..."
}
```

## Eagle Advantage Use Cases

```bash
# Score a batch of leads with concurrent analysis
python3 skills/swarms-orchestration/scripts/orchestrate.py concurrent \
  --agents "contractingExpert,InsuranceAnalyst,SalesStrategist" \
  --task "$(cat lead_summary.txt)"

# Generate a market report with hierarchical decomposition
python3 skills/swarms-orchestration/scripts/orchestrate.py hierarchical \
  --director "Research Director" \
  --agents "PermitAnalyst,WeatherAnalyst,CompetitorAnalyst" \
  --task "Produce Q2 2026 the-city contracting market intelligence report"
```

## Testing

```bash
python3 skills/swarms-orchestration/scripts/test_orchestrate.py
# Expected: 15/15 tests pass (includes 2 live LLM tests if OPENAI_API_KEY set)
```
