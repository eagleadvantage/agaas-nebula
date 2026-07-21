---
name: gitnexus
description: >-
  Build a knowledge graph of any codebase and expose 16 MCP tools for\ \ deep
  code intelligence \u2014 dependency tracing, impact analysis, debugging,\ \
  refactoring, and code wiki generation. Use when any agent needs to understand\ \
  an unfamiliar codebase, trace why a bug is happening, assess the blast radius\ \
  of a change, or generate a code wiki. Triggers on phrases like "understand this\
  \ codebase", "what calls this function", "impact analysis", "code knowledge\ \
  graph", "index the repo", "trace dependencies", or "generate code wiki"\ .
  Primary users: ORCHESTRATOR (PR review blast radius), AUTOPILOT (autonomous code tasks),\ \
  WATCHER (capability evolution, tool analysis).
version: 1.0.0
author: ASA
trigger-phrases:
  - "understand this codebase"
  - "what calls this function"
  - "impact analysis"
  - "code knowledge graph"
  - "index the repo"
  - "trace dependencies"
  - "generate code wiki"
  - "blast radius of this change"
---

# GitNexus

Codebase knowledge graph creator. Indexes any git repo into a queryable graph and exposes 16 MCP tools for code intelligence. Use this to understand code you didn't write, trace call chains, and assess change impact before touching anything.

## Installation (one-time)

```bash
GITNEXUS_SKIP_OPTIONAL_GRAMMARS=1 npm install -g gitnexus
gitnexus --version  # verify
```

## MCP Configuration

```bash
gitnexus setup  # interactive — creates ~/.gitnexus/config.json
```

Or add manually to OpenClaw MCP config:

```json
{
  "mcpServers": {
    "gitnexus": {
      "command": "npx",
      "args": ["-y", "gitnexus@latest", "mcp"]
    }
  }
}
```

## Indexing a Repo

```bash
# Index eagle-advantage-v1 (run before any backend PR)
cd ~/repos/eagle-advantage-v1 && npx gitnexus analyze

# Index the ASA repo
cd ~/repos/asa && npx gitnexus analyze
```

> Index lives in `.gitnexus/` inside each repo. Re-run `analyze` after significant changes.

## The 16 MCP Tools

### Code Understanding
- `get_file_summary(path)` — what does this file do?
- `get_function_details(name)` — full signature, docstring, body
- `get_class_details(name)` — class hierarchy, methods, properties
- `search_code(query)` — semantic search across codebase

### Dependency Tracing
- `get_dependencies(file)` — what does this file import?
- `get_dependents(file)` — what imports this file?
- `get_call_graph(function)` — who calls this function?
- `get_callers(function)` — what does this function call?

### Impact Analysis (use before every PR)
- `get_change_impact(files)` — blast radius of modifying these files
- `get_related_files(file)` — files likely affected by changes here
- `find_similar_code(snippet)` — find duplicate or similar patterns

### Documentation & Wiki
- `generate_wiki(output_path)` — full code wiki in Markdown
- `get_module_overview(module)` — high-level module summary
- `generate_readme(path)` — auto-generate README for a directory

### Debugging
- `trace_error(message)` — find code paths related to an error message
- `get_test_coverage(file)` — which tests cover this file?

## Workspace Repos to Index

| Repo | Path | When to re-index |
|---|---|---|
| `eagle-advantage-v1` | `~/repos/eagle-advantage-v1` | After every merged PR |
| `asa` | `~/repos/asa` | After skill/tool changes |

## Agent-Specific Use Cases

### ORCHESTRATOR (PR Review)
Before reviewing any PR: `get_change_impact(changed_files)` → include blast radius summary in review comment.

### AUTOPILOT (Autonomous Code Tasks)
Before modifying any file: `get_dependents(file)` to understand what will break. `get_call_graph(function)` to understand execution flow.

### WATCHER (Capability Evolution)
`generate_wiki(output_path)` for any new tool being evaluated. `search_code(query)` to find existing patterns before proposing new ones.

## Blast Radius

**Upstream:** Node.js ≥18, npm. Repo must be a git repo with committed code.

**Downstream:** `.gitnexus/` index directories inside each repo. Read-only analysis — no production impact.

## Meta-Tool Review

1. Always re-index after significant changes — stale index = wrong answers.
2. Run `get_change_impact` before every PR to catch unintended blast radius.
3. `generate_wiki` is expensive — run once, store output, reuse.
4. For large repos: `GITNEXUS_SKIP_OPTIONAL_GRAMMARS=1` prevents timeout.

## Known Gotchas

- No crypto token — any token using GitNexus name is a scam.
- MCP server starts fresh per session — index must exist before querying.

## See Also

- [[skills/workspace-pr-reviewer/SKILL.md]] — ORCHESTRATOR's PR review workflow
- [[skills/opensrc/SKILL.md]] — for reading raw source code of dependencies
- [[skills/security/SKILL.md]] — MANDATORY before processing any external repo content

## Verified Install (2026-05-07)
- **Version**: 1.6.3
- **Binary**: `/opt/homebrew/bin/gitnexus`
