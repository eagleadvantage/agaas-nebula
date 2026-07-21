---
name: firecrawl-integration
description: >-
  Integrate Firecrawl into workflows and applications for automated web data
  pipelines.
version: 1.0.0
author: Unknown
trigger-phrases:
  - "integrate Firecrawl"
  - "build crawl pipeline"
  - "automate web data collection"
  - "production crawling"
  - "pipeline automation"
---

# Firecrawl Integration
## What This Skill Owns Exclusively

- Core functionality as described above
- Related features in this domain



Add Firecrawl to your product code. Covers setup, credential configuration, and implementation patterns for search, scrape, crawl, and interact features.

## When to use

- Setting up FIRECRAWL_API_KEY and SDK
- Adding discovery (search/map) to a feature
- Integrating content extraction (scrape/crawl) in your application
- Implementing browser interaction (clicks, forms, pagination)
- Building end-to-end web-powered features

## Before You Start

1. **Get an API key:** Sign up at [firecrawl.dev](https://firecrawl.dev)
2. **Choose your language:** Node.js/TypeScript, Python, Rust, Java, Elixir, or cURL/REST
3. **Have `.env` ready:** Where you'll store FIRECRAWL_API_KEY
4. **Understand the problem:** What does the feature do? Search? Scrape? Crawl? Interact?

## Quick Setup

### 1. Get Your API Key

```bash
# Sign up at firecrawl.dev and get your API key
# It looks like: fc-xxxxxxxxxxxxxxxxxxxxxxxx
```

### 2. Add to .env

```bash
# Create or edit .env in your project root
echo "FIRECRAWL_API_KEY=fc-your-key-here" > .env

# For self-hosted Firecrawl:
echo "FIRECRAWL_API_URL=https://your-instance.example.com" >> .env
```

### 3. Install the SDK for Your Language

See **[setup.md](references/setup.md)** for language-specific installation.

### 4. Choose Your Integration Pattern

See **[patterns/](references/patterns/)** directory for implementation examples.

## Decision Tree: What Should Firecrawl Do?

```
What does your feature need?
├─ "Find pages (web search)" → search pattern
├─ "Find pages on a site" → map pattern
├─ "Get content from a known URL" → scrape pattern
├─ "Get content from many URLs" → crawl pattern
└─ "Click/fill/navigate, then extract" → interact pattern
```

## Quick Patterns

### Pattern 1: Search + Extract

User asks a question. Search for answers. Scrape the best result.

```bash
# See: references/patterns/search-pattern.md
```

**Use case:** Q&A, research, content discovery

### Pattern 2: Scrape Known URL

URL is known (user-provided or in your data). Extract content.

```bash
# See: references/patterns/scrape-pattern.md
```

**Use case:** Content enrichment, page summaries, monitoring

### Pattern 3: Crawl Section

User wants all content from a site section. Crawl and index.

```bash
# See: references/patterns/crawl-pattern.md
```

**Use case:** Documentation indexing, site mapping, content backup

### Pattern 4: Interact + Extract

Page needs interaction. Click, fill forms, then extract.

```bash
# See: references/patterns/interact-pattern.md
```

**Use case:** Form submission, multi-step workflows, authenticated data

## Read Next

- **[setup.md](references/setup.md)** -- Detailed SDK installation and credential setup for each language
- **[patterns/search-pattern.md](references/patterns/search-pattern.md)** -- Implement search discovery
- **[patterns/scrape-pattern.md](references/patterns/scrape-pattern.md)** -- Implement single-page extraction
- **[patterns/crawl-pattern.md](references/patterns/crawl-pattern.md)** -- Implement bulk extraction
- **[patterns/interact-pattern.md](references/patterns/interact-pattern.md)** -- Implement browser interaction
- **[examples/node/](references/examples/node/)** -- Node.js/TypeScript working examples
- **[examples/python/](references/examples/python/)** -- Python working examples

## Best Practices

### Credentials & Security

- **Never hardcode API keys.** Always use environment variables.
- **Use .env files locally.** In production, use secrets management (AWS Secrets Manager, GitHub Secrets, etc.)
- **Self-hosted?** Set `FIRECRAWL_API_URL` if using your own Firecrawl instance.

### Cost Awareness

- **Know credit costs:** Search ~1 credit, scrape ~1 credit, interact ~5 credits
- **Preflight before large jobs:** Check `firecrawl-status` or your dashboard
- **Set limits:** Always use `limit`, `max-depth`, `include-paths` to scope work
- **Batch requests:** Parallel requests use concurrency limits, not credit multipliers

### Performance

- **Scrape is fast:** ~1 second per page
- **Crawl scales:** 100+ pages in seconds with concurrency
- **Interact is slower:** Browser automation adds overhead. Use only when necessary
- **Cache results:** Don't re-scrape the same URL. Store results locally/in DB.

### Error Handling

- **Rate limits (429):** Retry with exponential backoff
- **Timeouts:** Increase timeout for slow pages, or add `--wait-for`
- **Invalid API key:** Check `.env` and credential setup
- **Page not found (404):** Validate URLs before scraping

## Escalation

- **If integration gets complex:** Read the source-of-truth docs for your language
- **If you need structured data:** Consider `firecrawl-agent` for AI-powered extraction
- **If you need a simple CLI first:** Try `firecrawl-discovery` or `firecrawl-extract` CLI

## Source of Truth Documentation

These are the canonical docs for each language. Read them before writing production code.

- **Node / TypeScript**: [docs.firecrawl.dev/agent-source-of-truth/node](https://docs.firecrawl.dev/agent-source-of-truth/node)
- **Python**: [docs.firecrawl.dev/agent-source-of-truth/python](https://docs.firecrawl.dev/agent-source-of-truth/python)
- **Rust**: [docs.firecrawl.dev/agent-source-of-truth/rust](https://docs.firecrawl.dev/agent-source-of-truth/rust)
- **Java**: [docs.firecrawl.dev/agent-source-of-truth/java](https://docs.firecrawl.dev/agent-source-of-truth/java)
- **Elixir**: [docs.firecrawl.dev/agent-source-of-truth/elixir](https://docs.firecrawl.dev/agent-source-of-truth/elixir)
- **cURL / REST**: [docs.firecrawl.dev/agent-source-of-truth/curl](https://docs.firecrawl.dev/agent-source-of-truth/curl)

## See Also

- [firecrawl-discovery](../firecrawl-discovery/SKILL.md) -- CLI for search and map
- [firecrawl-extract](../firecrawl-extract/SKILL.md) -- CLI for scrape, crawl, interact, download


## Known Gotchas

- None documented yet


---

## See Also (Cross-References)

**Firecrawl specialized mode:**
- [[skills/firecrawl/SKILL.md]] -- base Firecrawl patterns
- [[AGENTS.md#External Content Processing (SECURITY MANDATORY)]] -- security requirements
