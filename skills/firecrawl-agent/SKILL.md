---
name: firecrawl-agent
description: >-
  Autonomous agent for web crawling tasks using Firecrawl with planning and
  decision-making.
version: 1.0.0
author: Unknown
trigger-phrases:
  - "autonomous web scraping"
  - "agentic crawl"
  - "self-planning web extraction"
  - "intelligent crawl strategy"
  - "agent-based web crawling"
---

# firecrawl agent
## What This Skill Owns Exclusively

- Core functionality as described above
- Related features in this domain



AI-powered autonomous extraction. The agent navigates sites and extracts structured data (takes 2-5 minutes).

## When to Use

- You need structured data from complex multi-page sites
- Manual scraping would require navigating many pages
- You want the AI to figure out where the data lives

## Quick Start

```bash
# Extract structured data
firecrawl agent "extract all pricing tiers" --wait -o .firecrawl/pricing.json

# With a JSON schema for structured output
firecrawl agent "extract products" \
  --schema '{"type":"object","properties":{"name":{"type":"string"},"price":{"type":"number"}}}' \
  --wait -o .firecrawl/products.json

# Focus on specific pages
firecrawl agent "get feature list" --urls "<url>" --wait -o .firecrawl/features.json
```

## Options

| Option                 | Description                               |
| ---------------------- | ----------------------------------------- |
| `--urls <urls>`        | Starting URLs for the agent               |
| `--model <model>`      | Model to use: spark-1-mini or spark-1-pro |
| `--schema <json>`      | JSON schema for structured output         |
| `--schema-file <path>` | Path to JSON schema file                  |
| `--max-credits <n>`    | Credit limit for this agent run           |
| `--wait`               | Wait for agent to complete                |
| `--pretty`             | Pretty print JSON output                  |
| `-o, --output <path>`  | Output file path                          |

## Tips

- Always use `--wait` to get results inline. Without it, returns a job ID.
- Use `--schema` for predictable, structured output. Without a schema, the agent returns freeform data.
- Agent runs consume more credits than simple scrapes. Use `--max-credits` to cap spending.
- For simple single-page extraction, prefer `firecrawl-extract` with `scrape`. It's faster and cheaper.

## When NOT to Use Agent

- **Single static page:** Use `firecrawl-extract` with `scrape` instead (cheaper, faster).
- **Bulk docs site:** Use `firecrawl-extract` with `crawl` instead.
- **Simple URL list:** Use `firecrawl-discovery` with `map` first, then `firecrawl-extract` with `scrape`.

Agent mode is for complex, multi-page extraction where you don't know which pages contain the data.

## See Also

- `firecrawl-extract` -- Simpler single-page extraction (scrape, crawl, interact, download)
- `firecrawl-discovery` -- Find URLs before extraction (search, map)
- `firecrawl-integration` -- Integrate agent mode into product code


## Known Gotchas

- None documented yet


---

## See Also (Cross-References)

**Firecrawl agentic mode:**
- [[skills/firecrawl/SKILL.md]] -- base Firecrawl patterns
- [[AGENTS.md#External Content Processing (SECURITY MANDATORY)]] -- security requirements
