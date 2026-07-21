# Crawl: Detailed Options

Bulk extract content from a website, crawling pages following links up to specified limits.

## Command

```bash
firecrawl crawl "<url>" [options]
```

## Options

| Option | Description | Example |
|--------|-------------|---------|
| `--wait` | Wait for crawl to complete (blocking) | `--wait` |
| `--progress` | Show progress while waiting | `--progress` |
| `--limit <n>` | Max pages to crawl (default: 100) | `--limit 50` |
| `--max-depth <n>` | Max link depth to follow (default: 2) | `--max-depth 3` |
| `--include-paths <paths>` | Only crawl URLs matching these paths | `--include-paths /docs,/api` |
| `--exclude-paths <paths>` | Skip URLs matching these paths | `--exclude-paths /zh,/ja,/fr` |
| `--delay <ms>` | Delay between requests (respect rate limits) | `--delay 500` |
| `--max-concurrency <n>` | Max parallel workers | `--max-concurrency 5` |
| `--format <formats>` | Output formats (same as scrape) | `--format markdown,links` |
| `--wait-for <ms>` | Wait for JS rendering (milliseconds) | `--wait-for 2000` |
| `--only-main-content` | Strip nav, footer, sidebar | `--only-main-content` |
| `--pretty` | Pretty print JSON output | `--pretty` |
| `-o, --output <path>` | Output file path | `-o .firecrawl/crawl.json` |

## Output Format

### JSON Output (array of pages)

```json
{
  "success": true,
  "data": [
    {
      "url": "https://docs.example.com/",
      "markdown": "# Welcome to Docs...",
      "links": ["https://docs.example.com/getting-started"]
    },
    {
      "url": "https://docs.example.com/getting-started",
      "markdown": "# Getting Started...",
      "links": []
    }
  ]
}
```

## Common Patterns

### Crawl a Documentation Site with Limits

```bash
firecrawl crawl "https://docs.example.com" \
  --include-paths /docs \
  --limit 50 \
  --wait \
  -o .firecrawl/docs.json
```

### Crawl with Depth and Path Filtering

```bash
firecrawl crawl "https://example.com" \
  --max-depth 3 \
  --include-paths "/blog,/news" \
  --exclude-paths "/author,/category" \
  --limit 100 \
  --wait \
  -o .firecrawl/content.json
```

### Crawl and Get Links Only

```bash
firecrawl crawl "https://docs.example.com" \
  --format links \
  --limit 200 \
  --wait \
  -o .firecrawl/site-structure.json

# Extract unique URLs
jq -r '.data[].links[]' .firecrawl/site-structure.json | sort | uniq
```

### Crawl with Screenshots

```bash
firecrawl crawl "https://example.com" \
  --include-paths "/products" \
  --format markdown,screenshot \
  --limit 30 \
  --wait \
  -o .firecrawl/product-pages.json
```

### Crawl with Delay (Respect Rate Limits)

```bash
firecrawl crawl "https://example.com" \
  --delay 1000 \
  --max-concurrency 2 \
  --limit 50 \
  --wait \
  -o .firecrawl/crawl-respectful.json
```

### Async Crawl (without --wait)

```bash
# Start the crawl (returns job ID)
firecrawl crawl "https://docs.example.com" --limit 100

# Check status later
firecrawl crawl <job-id>

# Once done, get results (varies by API)
```

## Processing Crawl Results

### Count Pages Crawled

```bash
jq '.data | length' .firecrawl/docs.json
```

### Extract All URLs

```bash
jq -r '.data[].url' .firecrawl/docs.json
```

### Find Pages by Pattern

```bash
# Find all API reference pages
jq '.data[] | select(.url | contains("/api/"))' .firecrawl/docs.json

# Find pages with specific content
jq '.data[] | select(.markdown | contains("authentication"))' .firecrawl/docs.json
```

### Create Markdown Index

```bash
# Save all pages to individual files
jq -r '.data[] | 
  {url: .url, markdown: .markdown} | 
  @base64' .firecrawl/docs.json | while read line; do
    decoded=$(echo "$line" | base64 -d)
    url=$(echo "$decoded" | jq -r '.url')
    filename=$(echo "$url" | sed 's|https://||' | sed 's|/|_|g')
    echo "$decoded" | jq -r '.markdown' > ".firecrawl/$filename.md"
  done
```

## Tips

- **Always use `--wait` for immediate results:** Without it, crawl returns async job ID.
- **Use `--include-paths` to scope crawls:** Don't crawl entire site when you only need one section.
- **Path filtering with multiple values:** Use comma-separated: `--include-paths /docs,/api,/guides`
- **`--max-depth` prevents runaway crawls:** Default is 2. Set higher for deep sites, lower for shallow.
- **`--delay` is important for politeness:** Add delays between requests to not overload target server.
- **Check credit usage:** `firecrawl credit-usage` shows remaining credits before large crawls.
- **Crawl consumes credits per page:** Each page costs credits. Plan large crawls carefully.

## Credit Estimation

- **Scrape:** 1 credit per page (default format)
- **With formats:** 1 credit + extra for additional formats
- **With `--query`:** 5 credits (additional)
- **Screenshots:** Extra credits depending on resolution
- **Large pages:** May cost slightly more

Example: Crawl 100 pages with markdown + links = ~100-120 credits

## Escalation

- **If crawl is too slow:** Use `--max-concurrency` to increase parallelism
- **If crawl is hammering the server:** Use `--delay` to add backoff
- **If you need interaction first:** Use [scrape + interact](interact.md), then crawl
- **If you need local files:** Use [download.md](download.md) instead

## See Also

- [scrape.md](scrape.md) — Single page extraction
- [download.md](download.md) — Bulk download to local files
- [interact.md](interact.md) — Multi-step browser interaction
