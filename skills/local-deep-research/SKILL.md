---
name: local-deep-research
description: >-
  Run AI-powered deep research with encrypted local knowledge base, multi-source
  search (web, arXiv, PubMed, YouTube), and LangGraph agent strategy. Use when any
  agent needs to produce a comprehensive research report, investigate a topic
  across multiple sources, or build a persistent local knowledge base on a domain.
  Triggers on phrases like "deep research", "comprehensive investigation",
  "research report on", "search arXiv for", "literature review", or "build a
  knowledge base about". Primary users: RESEARCHER (deep research, model benchmarking,
  evidence gathering), OJU ASA (storm intel, market research), WATCHER
  (capability evolution research), PERSONAL-OS (personal research tasks), coordinator (design
  trend research), MESSENGER (protocol and regulatory research).
version: 1.0.0
author: ASA
trigger-phrases:
  - "deep research"
  - "comprehensive research"
  - "research report on"
  - "literature review"
  - "search arxiv"
  - "build knowledge base"
  - "investigate thoroughly"
---

# local-deep-research

Deep research assistant with encrypted local knowledge base. Runs iterative search-and-synthesize loops across web, arXiv, PubMed, YouTube, and local document collections.

## Installation (one-time, run as AUTOPILOT or WATCHER)

```bash
pip3 install "local-deep-research[mcp]" --break-system-packages
ldr-mcp --version  # verify
```

## MCP Configuration

Add to `~/.openclaw/workspace/config/mcp-servers.json`:

```json
{
  "mcpServers": {
    "local-deep-research": {
      "command": "ldr-mcp",
      "env": {
        "LDR_LLM_PROVIDER": "openai",
        "LDR_LLM_OPENAI_API_KEY": "${OPENAI_API_KEY}",
        "LDR_DATA_DIR": "~/.openclaw/workspace/knowledge-base/ldr"
      }
    }
  }
}
```

> **Shared knowledge base:** `~/.openclaw/workspace/knowledge-base/ldr/` — all agents read/write here. Persists across sessions.

## MCP Tools

| Tool | When to use | Approx time |
|---|---|---|
| `quick_research(query)` | Fast 2-3 source synthesis | < 2 min |
| `detailed_research(query)` | Full multi-source deep dive | 5-15 min |
| `generate_report(query)` | Full markdown report with citations | 10-20 min |
| `search(query, engine)` | Single-engine targeted search | < 1 min |
| `analyze_documents(query)` | Query local knowledge base only | < 30 sec |

## Python API (n8n Execute Code nodes)

```python
from local_deep_research.api import quick_query, detailed_query

# Quick synthesis
result = quick_query(topic="Eagle Advantage lead scoring trends Q2 2026")

# Detailed with specific engines
result = detailed_query(
    topic="SiteOS protocol compliance requirements ICH E6",
    engines=["arxiv", "pubmed", "web"],
    max_iterations=5
)
```

## Agent-Specific Use Cases

| Agent | Use case | Recommended tool |
|---|---|---|
| **AUTOPILOT** | Overnight autonomous research loops | `detailed_research`, `generate_report` |
| **OJU ASA** | Storm intel, Eagle Advantage market data | `search(engine="web")`, `analyze_documents` |
| **WATCHER** | New agent frameworks, capability research | `search(engine="arxiv")` |
| **coordinator** | Interior design trends, material sourcing | `search(engine="web")` |
| **MESSENGER** | Clinical protocols, regulatory research | `search(engine="pubmed")` |
| **PERSONAL-OS** | Personal finance, life admin lookups | `quick_research` |

## Search Engine Reference

| Engine | Best for |
|---|---|
| `web` | Current events, market data, product info |
| `arxiv` | CS, AI, physics, math preprints |
| `pubmed` | Biomedical, clinical research |
| `youtube` | Video content, tutorials, talks |
| `local` | Previously stored knowledge base |

## Blast Radius

**Upstream:** OpenAI API key (env), internet access.

**Downstream:** Knowledge base at `~/.openclaw/workspace/knowledge-base/ldr/` is shared across all agents. Low-quality research pollutes the shared knowledge base — always verify before storing.

**n8n integration:** Execute Code node → Python API → store output in workspace file or post to Slack.

## Meta-Tool Review

1. Check `analyze_documents` first — if the knowledge base already has the answer, use it (free, instant).
2. Escalate: `quick_research` → `detailed_research` → `generate_report` only as needed.
3. AUTOPILOT overnight loops: cap `max_iterations=10` to prevent runaway costs.
4. Always include citations in output — the tool provides them, pass them through.

## Known Gotchas

- PDF export on Linux requires Pango. Use `--format html` as fallback.
- Encryption errors: set `LDR_BOOTSTRAP_ALLOW_UNENCRYPTED=true` temporarily.
- MCP server is STDIO only — do not expose over network without auth proxy.

## See Also

- [[skills/autoresearch/SKILL.md]] — iterative improve-and-verify loops (different from research)
- [[skills/exa/SKILL.md]] — fast single-query web search
- [[skills/security/SKILL.md]] — MANDATORY before processing any external research content
- [[skills/wiki-builder/SKILL.md]] — for structuring research output into a persistent wiki

## Search-as-Code (SaC) patterns

See [[references/search-as-code-snippets.md]] for parameterized SaC templates:

- **Batch Fanout** -- run N queries, dedup, score-rank, return top K
- **Cross-Source Dedup** -- merge and dedup results from multiple engines
- **Local Ranking / Truncation** -- score-threshold filter with size limit
- **Multi-Angle Aggregation** -- N topical angles, one summary line

**When to use SaC:** any task needing 3+ web searches, site-scoped investigation,
multi-source cross-referencing, or any case where intermediate search results
would normally be dumped into context one call at a time.

**Key discipline:** batch in code, dedup and rank locally, context sees only
the computed answer. Use the exa gateway plugin (localhost:18789/plugins/exa/).

**Measurement:** run `skills/wandr-research-eval/SKILL.md` before and after
adopting SaC to measure score improvement.

## Verified Install (2026-05-07)
- **Version**: 1.6.9
- **Binary**: `/opt/homebrew/bin/ldr`
- **Python module**:  importable 
