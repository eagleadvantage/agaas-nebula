---
name: firecrawl-discovery
description: >-
  Discover and map website structure using Firecrawl discovery features.
version: 1.0.0
author: Unknown
trigger-phrases:
  - "discover website structure"
  - "find all site pages"
  - "map site hierarchy"
  - "explore domain content"
  - "site reconnaissance"
---

# Firecrawl Discovery
## What This Skill Owns Exclusively

- Core functionality as described above
- Related features in this domain



Discover pages and URLs: search the web for sources, or map a site to find specific pages before extraction.

## When to use

**Search:** You have a query but no specific URL. You need to find pages, answer questions, or discover sources.

**Map:** You have a domain but need to find a specific page. You want to list all URLs on a site before scraping or crawling.

**Together:** Discovery is the first step before deeper extraction -- find → extract → interact.

## Decision Tree

```
Do you have a specific URL?
├─ NO → Use SEARCH (find pages by query)
│   ├─ Want full page content too? → --scrape
│   └─ Just want results? → basic search
│
└─ YES → Use MAP (find pages within that domain)
    ├─ Looking for one page? → --search "query"
    └─ Want all URLs? → full map
```

## Quick Start: Search

Find sources with a query. Optionally scrape full content from results.

```bash
# Basic search
firecrawl search "your query" -o .firecrawl/result.json --json

# Search and scrape full content
firecrawl search "your query" --scrape -o .firecrawl/scraped.json --json

# News results from past day
firecrawl search "your query" --sources news --tbs qdr:d -o .firecrawl/news.json --json

# Filter by category
firecrawl search "github authentication" --categories github -o .firecrawl/results.json --json
```

## Quick Start: Map

Discover URLs on a site, optionally filter by search.

```bash
# Find a specific page on a large site
firecrawl map "https://docs.example.com" --search "authentication" -o .firecrawl/filtered.txt

# Get all URLs on a site
firecrawl map "https://docs.example.com" --limit 500 --json -o .firecrawl/urls.json

# Include subdomains
firecrawl map "https://example.com" --include-subdomains --json -o .firecrawl/all-urls.json
```

## Read Next

- **[search.md](references/search.md)** -- Search options (sources, filters, time-based search, categories)
- **[map.md](references/map.md)** -- Map options (depth, path filtering, sitemap handling)
- **[examples/](references/examples/)** -- Working search and map examples
- **[firecrawl-extract](../firecrawl-extract/SKILL.md)** -- Next step: extract from discovered URLs

## Tips

- **Search + scrape combo:** Use `--scrape` to fetch full content from results. Saves time -- don't re-scrape URLs separately.
- **Always output to `.firecrawl/`** to avoid bloating context or cluttering the workspace.
- **Use `jq` to extract URLs:** `jq -r '.data.web[].url' .firecrawl/search.json`
- **Map + scrape pattern:** Use `map --search` to find the right URL, then `scrape` it.

## Common Patterns

### Pattern: Question Answering with Sources

```bash
# 1. Search for relevant pages
firecrawl search "How to authenticate with OAuth 2.0" --sources web --scrape -o .firecrawl/oauth-sources.json

# 2. Read the results to extract URLs
jq -r '.data.web[].url' .firecrawl/oauth-sources.json

# 3. Next: use firecrawl-extract to scrape selected URLs for detailed content
```

### Pattern: Site Exploration

```bash
# 1. Discover what's on the site
firecrawl map "https://docs.example.com" --json -o .firecrawl/site-map.json

# 2. Search within it for a specific section
firecrawl map "https://docs.example.com" --search "api-reference" -o .firecrawl/api-pages.txt

# 3. Next: use firecrawl-extract to scrape the specific pages
```

### Pattern: News Monitoring

```bash
# 1. Search for recent news on a topic
firecrawl search "Tesla earnings report" --sources news --tbs qdr:d --limit 20 --scrape -o .firecrawl/news-today.json

# 2. Parse the results with jq or your application
# 3. Next: monitor these sources periodically with firecrawl-extract
```

## See Also

- [firecrawl-extract](../firecrawl-extract/SKILL.md) -- Scrape, crawl, interact, and download from discovered URLs
- [firecrawl-integration](../firecrawl-integration/SKILL.md) -- Integrate discovery into your application code
- Firecrawl API Docs -- [docs.firecrawl.dev](https://docs.firecrawl.dev)


## Known Gotchas

- None documented yet


---

## See Also (Cross-References)

**Firecrawl specialized mode:**
- [[skills/firecrawl/SKILL.md]] -- base Firecrawl patterns
- [[AGENTS.md#External Content Processing (SECURITY MANDATORY)]] -- security requirements
