---
name: firecrawl-extract
description: >-
  Extract structured data from websites using Firecrawl with schema-based
  parsing.
version: 1.0.0
author: Unknown
trigger-phrases:
  - "extract structured data"
  - "parse HTML schema"
  - "get JSON from website"
  - "semantic data extraction"
  - "schema-based parsing"
---

# Firecrawl Extract
## What This Skill Owns Exclusively

- Core functionality as described above
- Related features in this domain



Extract content from URLs. One page, many pages, with interaction, or save locally.

## When to use

**Scrape:** One URL, get markdown or HTML. Static or JS-rendered content.

**Crawl:** Many pages on a site. Scrape a section (e.g., all `/docs/`).

**Interact:** Scrape first, then click, fill forms, navigate, handle pagination.

**Download:** Save an entire site to local files. Combines map + scrape with organized structure.

## Decision Tree

```
Do you have specific URL(s)?
├─ YES, ONE URL → Use SCRAPE
│   ├─ Content requires interaction? → SCRAPE first, then INTERACT
│   └─ Just want content? → SCRAPE with appropriate format
│
├─ YES, MANY URLS (same site) → Use CRAWL
│   ├─ Want local files? → DOWNLOAD
│   └─ Want JSON output? → CRAWL
│
└─ NO URLs → Use DISCOVERY first
    └─ (firecrawl-discovery: search or map)
```

## Quick Start: Scrape

Extract content from one URL.

```bash
# Get markdown from a page
firecrawl scrape "https://example.com/article" -o .firecrawl/article.md

# Get markdown + links
firecrawl scrape "https://example.com" --format markdown,links -o .firecrawl/page.json --json

# Main content only (no nav, footer)
firecrawl scrape "https://example.com/article" --only-main-content -o .firecrawl/clean.md

# Wait for JavaScript to render
firecrawl scrape "https://example.com/dashboard" --wait-for 3000 -o .firecrawl/dashboard.md

# Ask a question about the page (5 credits, good for summaries)
firecrawl scrape "https://example.com/pricing" --query "What is the enterprise plan price?" -o .firecrawl/pricing-answer.txt

# Multiple URLs (concurrent)
firecrawl scrape https://example.com https://example.com/blog https://example.com/docs
```

## Quick Start: Crawl

Extract content from many pages on a site.

```bash
# Crawl a site section with limit
firecrawl crawl "https://docs.example.com" --include-paths /docs --limit 50 --wait -o .firecrawl/crawl.json

# Full crawl with depth limit
firecrawl crawl "https://example.com" --max-depth 3 --limit 100 --wait -o .firecrawl/crawl.json

# Get job status (if not using --wait)
firecrawl crawl <job-id>
```

## Quick Start: Interact

Scrape a page, then interact with it (clicks, forms, pagination).

```bash
# 1. Scrape a page first
firecrawl scrape "https://example.com/search"

# 2. Interact with the page (natural language)
firecrawl interact --prompt "Click the search button"
firecrawl interact --prompt "Fill in the search box with 'authentication' and submit"

# 3. Extract results
firecrawl interact --prompt "Extract all product names from the results"

# 4. Stop the session
firecrawl interact stop
```

## Quick Start: Download

Save an entire site to local files.

```bash
# Interactive wizard
firecrawl download "https://docs.example.com"

# With screenshots and limit
firecrawl download "https://docs.example.com" --screenshot --limit 50 -y

# Filter to specific sections
firecrawl download "https://docs.example.com" --include-paths "/features,/sdks" -y

# Skip translations
firecrawl download "https://docs.example.com" --exclude-paths "/zh,/ja" -y
```

## Read Next

- **[scrape.md](references/scrape.md)** -- All scrape options, formats, and advanced techniques
- **[crawl.md](references/crawl.md)** -- Crawl limits, path filtering, depth control
- **[interact.md](references/interact.md)** -- Browser interaction, profiles, multi-step flows
- **[download.md](references/download.md)** -- Bulk downloading, directory structure, filters
- **[examples/](references/examples/)** -- Working examples for each operation

## Escalation Pattern

```
SCRAPE (single page)
    ↓
  Scrape failed? → INTERACT (click, fill forms)
    ↓
  Need many pages? → CRAWL (same domain)
    ↓
  Want local files? → DOWNLOAD (organized directories)
```

## Common Patterns

### Pattern: Scrape + Extract Answer

Scrape a page and ask a question about it (5 credits).

```bash
firecrawl scrape "https://example.com/pricing" \
  --query "What is the price for a team of 10 people?" \
  -o .firecrawl/pricing-answer.txt
```

### Pattern: Scrape → Interact → Extract

1. Scrape a page
2. Interact to reveal content
3. Extract final result

```bash
# 1. Scrape initial page
firecrawl scrape "https://example.com/dashboard"

# 2. Click buttons, fill forms
firecrawl interact --prompt "Click the 'Load More' button three times"

# 3. Extract final content
firecrawl interact --prompt "Get all item names and prices as JSON"
```

### Pattern: Crawl a Documentation Site

```bash
firecrawl crawl "https://docs.example.com" \
  --include-paths /docs \
  --exclude-paths "/docs/zh,/docs/ja" \
  --limit 100 \
  --wait \
  -o .firecrawl/docs.json
```

### Pattern: Download + Index

```bash
# 1. Download a site
firecrawl download "https://docs.example.com" \
  --include-paths "/features,/sdks" \
  --limit 50 \
  -y

# 2. Index the downloaded files
find .firecrawl -name "*.md" -exec grep -l "api" {} \;

# 3. Process with your indexing tool
```

## Tips

- **Scrape is fastest:** Use scrape for single pages. Only escalate to interact if scrape fails.
- **--wait on crawl:** Without it, crawl returns a job ID for async polling. Use `--wait` for blocking behavior.
- **Multiple formats → JSON:** Using `--format markdown,links` outputs a JSON object with both.
- **Always quote URLs:** Shell interprets `?`, `&`, and `=` as special characters.
- **Save to `.firecrawl/`:** Keeps workspace clean and prevents context bloat.
- **--only-main-content:** Strips nav, footer, sidebar -- use for articles and blog posts.
- **Profiles for interaction:** Use `--profile <name>` to persist cookies and auth state across sessions.
- **Check credit usage:** `firecrawl credit-usage` before large crawls.

## See Also

- [firecrawl-discovery](../firecrawl-discovery/SKILL.md) -- Find pages and URLs first
- [firecrawl-integration](../firecrawl-integration/SKILL.md) -- Integrate into application code
- Firecrawl API Docs -- [docs.firecrawl.dev](https://docs.firecrawl.dev)


## Known Gotchas

- None documented yet


---

## See Also (Cross-References)

**Firecrawl data extraction:**
- [[skills/firecrawl/SKILL.md]] -- base Firecrawl patterns
- [[AGENTS.md#External Content Processing (SECURITY MANDATORY)]] -- content security
