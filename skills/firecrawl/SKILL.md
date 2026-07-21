---
name: firecrawl
description: >-
  Crawl and scrape websites at scale using Firecrawl API for data extraction.
version: 1.0.0
author: Unknown
trigger-phrases:
  - "crawl website"
  - "scrape web pages"
  - "extract structured data"
  - "bulk web data collection"
  - "intelligent HTML parsing"
---

# Firecrawl
## What This Skill Owns Exclusively

- Core functionality as described above
- Related features in this domain



Top-level entry point for all Firecrawl web operations. This skill routes to the consolidated skills based on what you need to do.

## Quick Setup Check

```bash
firecrawl --status
```

Expected output shows authentication, concurrency, and credits. If not authenticated, set `FIRECRAWL_API_KEY` in `.env` and reload.

## Skill Router

Choose the right skill based on task intent:

| You Want To... | Load This Skill |
|---|---|
| Find pages or discover URLs on a site | `firecrawl-discovery` |
| Extract content from URLs (scrape, crawl, interact, download) | `firecrawl-extract` |
| AI-powered structured data extraction from complex sites | `firecrawl-agent` |
| Integrate Firecrawl into product code (SDK, credentials, patterns) | `firecrawl-integration` |

## Workflow Escalation Pattern

Most Firecrawl tasks follow this progression:

```
1. DISCOVERY → firecrawl-discovery
   (find pages or URLs)
   
2. EXTRACTION → firecrawl-extract
   (pull content from URLs)
   
3. INTEGRATION → firecrawl-integration
   (if building into product code)
```

## Common Tasks at a Glance

**"Find pages about X"**
→ Load `firecrawl-discovery`, use `search`

**"Get content from this URL"**
→ Load `firecrawl-extract`, use `scrape`

**"Bulk download docs site"**
→ Load `firecrawl-extract`, use `crawl` or `download`

**"Extract pricing table as JSON"**
→ Load `firecrawl-agent`, use agent mode

**"Click through a form and scrape result"**
→ Load `firecrawl-extract`, use `scrape` + `interact`

**"Add Firecrawl to my Node.js app"**
→ Load `firecrawl-integration`, use setup + scrape-pattern

## Output & Organization

Unless the user specifies in-context return, write results to `.firecrawl/` with `-o`. Add `.firecrawl/` to `.gitignore`. Always quote URLs (shell interprets `?` and `&` specially).

```bash
firecrawl scrape "<url>" -o .firecrawl/page.md
```

Naming conventions:
- `.firecrawl/search-{query}.json`
- `.firecrawl/{site}-{path}.md`
- `.firecrawl/download-{domain}/`

## When NOT to Use Firecrawl

- **Built-in web search is sufficient:** If you just need a quick answer and don't need full page content, use `web_search` tool.
- **Simple URL fetch:** If you need just the HTML of a URL for a quick check, `web_fetch` may be simpler and cheaper.
- **Inside n8n workflows:** For scheduled scraping in n8n, use the HTTP Request node with Firecrawl's REST API directly -- no CLI needed.

## Credit Usage

```bash
firecrawl credit-usage
```

Each operation consumes credits:
- `search` without `--scrape`: 1 credit per query
- `search --scrape`: 1 credit per query + N credits per scraped page
- `scrape`: 1 credit per page (5 extra credits if using `--query`)
- `crawl`: 1 credit per page crawled
- `agent`: Variable (5-50+ credits based on complexity)

Check budget before bulk operations.

## Consolidated Architecture

As of 2026-04-22, Firecrawl skills were consolidated from 12 fragmented skills into 4 intent-based skills. Old skills were deprecated (see `reports/firecrawl-consolidation-investigation-2026-04-22.md`).

**Current structure:**
- `firecrawl` (this hub)
- `firecrawl-discovery` (search + map)
- `firecrawl-extract` (scrape + crawl + interact + download)
- `firecrawl-agent` (AI structured extraction)
- `firecrawl-integration` (SDK + build patterns)

## See Also

- Firecrawl official docs: https://docs.firecrawl.dev
- Consolidation report: `reports/firecrawl-consolidation-investigation-2026-04-22.md`
- Run `firecrawl --help` for full CLI options


## Known Gotchas

- None documented yet


---

## See Also (Cross-References)

**Operational context and governance:**
- [[skills/security/SKILL.md]] -- external content security requirements
- [[AGENTS.md#External Content Processing (SECURITY MANDATORY)]] -- security checklist
