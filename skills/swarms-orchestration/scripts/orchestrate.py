#!/usr/bin/env python3
"""
swarms-orchestration/scripts/orchestrate.py
Production multi-agent topology patterns using the Swarms framework.

This script provides reusable, composable multi-agent topologies for the
OpenClaw workspace. It wraps Swarms' core patterns with workspace-aware
defaults (OpenAI-compatible API, structured output, logging).

Topologies available:
  sequential   - Agents run in order; each receives the previous agent's output
  concurrent   - Agents run in parallel on the same task; results are aggregated
  hierarchical - A director agent breaks the task into subtasks for specialist agents
  spreadsheet  - Fan-out: N agents each process one row of a CSV/list
  mixture      - Ensemble: multiple agents vote/synthesize a final answer

Usage:
    python3 orchestrate.py sequential \
        --agents "researcher,writer,editor" \
        --task "Write a summary of Eagle Advantage contracting leads pipeline"

    python3 orchestrate.py concurrent \
        --agents "analyst,critic,strategist" \
        --task "Evaluate this lead: 3yr weather, 15yr roof, $350k equity"

    python3 orchestrate.py hierarchical \
        --director "Project Manager" \
        --agents "researcher,analyst,writer" \
        --task "Produce a market analysis for the-city contracting Q2 2026"

    python3 orchestrate.py spreadsheet \
        --agent "Lead Scorer" \
        --input leads.csv \
        --output scored_leads.csv

    python3 orchestrate.py mixture \
        --agents "analyst,strategist,critic" \
        --task "Should we target zip code 77084 this quarter?"

Environment:
    OPENAI_API_KEY  : Required (or compatible API key)
    OPENAI_BASE_URL : Optional (defaults to OpenAI; set for local/proxy)

When to use which topology:
    sequential   : Multi-step pipelines (research → draft → review)
    concurrent   : Parallel analysis where speed matters
    hierarchical : Complex tasks requiring decomposition by a director
    spreadsheet  : Batch processing (score 1000 leads, enrich 500 contacts)
    mixture      : High-stakes decisions requiring consensus
"""

import argparse
import json
import os
import sys
from pathlib import Path


def get_model():
    """Return the model name, defaulting to gpt-4.1-mini for cost efficiency."""
    return os.environ.get("SWARMS_MODEL", "gpt-4.1-mini")


def build_agent(name: str, system_prompt: str = None):
    """Build a Swarms Agent with workspace defaults."""
    from swarms import Agent
    from openai import OpenAI

    model = get_model()
    prompt = system_prompt or (
        f"You are {name}, a specialist agent in the OpenClaw workspace. "
        "Be concise, accurate, and structured in your responses."
    )
    return Agent(
        agent_name=name,
        system_prompt=prompt,
        model_name=model,
        max_loops=1,
        verbose=False,
    )


def run_sequential(agent_names, task, output_path=None):
    """Run agents in sequence: each receives the previous agent's output."""
    from swarms import SequentialWorkflow

    print(f"Sequential topology: {' → '.join(agent_names)}")
    agents = [build_agent(name) for name in agent_names]
    workflow = SequentialWorkflow(agents=agents, max_loops=1, verbose=False)
    result = workflow.run(task)
    return _save_and_return(result, output_path, "sequential", agent_names, task)


def run_concurrent(agent_names, task, output_path=None):
    """Run agents in parallel on the same task; aggregate results."""
    from swarms import ConcurrentWorkflow

    print(f"Concurrent topology: [{', '.join(agent_names)}] in parallel")
    agents = [build_agent(name) for name in agent_names]
    workflow = ConcurrentWorkflow(agents=agents, max_loops=1, verbose=False)
    result = workflow.run(task)
    return _save_and_return(result, output_path, "concurrent", agent_names, task)


def run_hierarchical(director_name, agent_names, task, output_path=None):
    """Director agent decomposes task; specialist agents execute subtasks."""
    from swarms import HierarchicalSwarm

    print(f"Hierarchical topology: {director_name} → [{', '.join(agent_names)}]")
    director = build_agent(
        director_name,
        system_prompt=(
            f"You are {director_name}, a director agent. "
            "Break down complex tasks into clear subtasks and delegate them to specialist agents. "
            "Synthesize their outputs into a coherent final result."
        )
    )
    workers = [build_agent(name) for name in agent_names]
    swarm = HierarchicalSwarm(
        director=director,
        agents=workers,
        max_loops=1,
        verbose=False,
    )
    result = swarm.run(task)
    return _save_and_return(result, output_path, "hierarchical", [director_name] + agent_names, task)


def run_spreadsheet(agent_name, input_path, output_path, task_template=None):
    """Fan-out: one agent processes each row of a CSV."""
    import pandas as pd
    from swarms import SpreadSheetSwarm

    print(f"SpreadSheet topology: {agent_name} × {input_path}")
    df = pd.read_csv(input_path)
    print(f"  Loaded {len(df)} rows from {input_path}")

    agent = build_agent(agent_name)
    template = task_template or "Process this row and provide a structured analysis: {row}"

    tasks = [template.format(row=row.to_dict()) for _, row in df.iterrows()]
    swarm = SpreadSheetSwarm(
        agents=[agent],
        max_loops=1,
        verbose=False,
        autosave_on=True,
        save_file_path=output_path or "spreadsheet_output.csv",
    )
    result = swarm.run(tasks)
    if output_path:
        print(f"  Results saved to {output_path}")
    return result


def run_mixture(agent_names, task, output_path=None):
    """Mixture of agents: ensemble vote/synthesis for high-stakes decisions."""
    from swarms import MixtureOfAgents

    print(f"Mixture topology: [{', '.join(agent_names)}] → synthesis")
    agents = [build_agent(name) for name in agent_names]
    aggregator = build_agent(
        "Synthesizer",
        system_prompt=(
            "You are a synthesis agent. Given multiple expert opinions on a question, "
            "produce a final, well-reasoned answer that weighs all perspectives. "
            "Be explicit about areas of agreement and disagreement."
        )
    )
    swarm = MixtureOfAgents(
        agents=agents,
        aggregator_agent=aggregator,
        aggregator_system_prompt=(
            "Synthesize the following expert opinions into a final recommendation:"
        ),
        layers=1,
        verbose=False,
    )
    result = swarm.run(task)
    return _save_and_return(result, output_path, "mixture", agent_names, task)


def _save_and_return(result, output_path, topology, agents, task):
    output = {
        "topology": topology,
        "agents": agents,
        "task": task,
        "result": result if isinstance(result, str) else str(result),
    }
    if output_path:
        Path(output_path).write_text(json.dumps(output, indent=2))
        print(f"  Result saved to {output_path}")
    print(f"\n{'='*60}")
    print(f"Result ({topology}):")
    print(output["result"][:2000] + ("..." if len(output["result"]) > 2000 else ""))
    return output


def main():
    parser = argparse.ArgumentParser(
        description="Swarms multi-agent orchestration patterns",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="topology", required=True)

    # sequential
    p_seq = sub.add_parser("sequential", help="Agents run in order, passing output forward")
    p_seq.add_argument("--agents", required=True, help="Comma-separated agent names")
    p_seq.add_argument("--task", required=True)
    p_seq.add_argument("--output", help="Save result to JSON file")

    # concurrent
    p_con = sub.add_parser("concurrent", help="Agents run in parallel on the same task")
    p_con.add_argument("--agents", required=True, help="Comma-separated agent names")
    p_con.add_argument("--task", required=True)
    p_con.add_argument("--output", help="Save result to JSON file")

    # hierarchical
    p_hier = sub.add_parser("hierarchical", help="Director decomposes task for specialist agents")
    p_hier.add_argument("--director", required=True, help="Director agent name")
    p_hier.add_argument("--agents", required=True, help="Comma-separated specialist agent names")
    p_hier.add_argument("--task", required=True)
    p_hier.add_argument("--output", help="Save result to JSON file")

    # spreadsheet
    p_sheet = sub.add_parser("spreadsheet", help="Fan-out: agent processes each CSV row")
    p_sheet.add_argument("--agent", required=True, help="Agent name")
    p_sheet.add_argument("--input", required=True, help="Input CSV file")
    p_sheet.add_argument("--output", help="Output CSV file")
    p_sheet.add_argument("--task-template", help="Task template with {row} placeholder")

    # mixture
    p_mix = sub.add_parser("mixture", help="Ensemble: agents vote, synthesizer produces final answer")
    p_mix.add_argument("--agents", required=True, help="Comma-separated agent names")
    p_mix.add_argument("--task", required=True)
    p_mix.add_argument("--output", help="Save result to JSON file")

    args = parser.parse_args()

    if not os.environ.get("OPENAI_API_KEY"):
        sys.exit("Error: OPENAI_API_KEY environment variable not set.")

    if args.topology == "sequential":
        run_sequential(args.agents.split(","), args.task, args.output)
    elif args.topology == "concurrent":
        run_concurrent(args.agents.split(","), args.task, args.output)
    elif args.topology == "hierarchical":
        run_hierarchical(args.director, args.agents.split(","), args.task, args.output)
    elif args.topology == "spreadsheet":
        run_spreadsheet(args.agent, args.input, args.output, args.task_template)
    elif args.topology == "mixture":
        run_mixture(args.agents.split(","), args.task, args.output)


if __name__ == "__main__":
    main()
