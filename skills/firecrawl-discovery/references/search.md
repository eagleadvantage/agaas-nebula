# Search: Detailed Options

Search the web for pages and optionally fetch full content.

## Command

```bash
firecrawl search "<query>" [options]
```

## Options

| Option | Description | Example |
|--------|-------------|---------|
| `--limit <n>` | Max number of results (default: 10) | `--limit 20` |
| `--sources <types>` | Source types: web, images, news | `--sources web,news` |
| `--categories <list>` | Filter by category: github, research, pdf, reddit, stackoverflow | `--categories github,stackoverflow` |
| `--tbs <qdr>` | Time-based search: qdr:h (hour), d (day), w (week), m (month), y (year) | `--tbs qdr:d` |
| `--location <location>` | Geographic location for results | `--location "San Francisco, CA"` |
| `--country <code>` | Country code (e.g., us, uk, de) | `--country us` |
| `--scrape` | Also fetch full page content for each result (5 credits per page) | `--scrape` |
| `--scrape-formats <formats>` | Formats when scraping: markdown, html, rawHtml, links | `--scrape-formats markdown,links` |
| `-o, --output <path>` | Output file path | `-o .firecrawl/search.json` |
| `--json` | Output as JSON (default: text) | `--json` |

## Output Format

### Without --scrape (just search results)

```json
{
  "data": {
    "web": [
      {
        "title": "Page Title",
        "url": "https://example.com/page",
        "snippet": "This is a summary of the page..."
      }
    ]
  }
}
```

### With --scrape (includes full content)

```json
{
  "data": {
    "web": [
      {
        "title": "Page Title",
        "url": "https://example.com/page",
        "snippet": "Summary...",
        "content": "# Full markdown content here...",
        "screenshot": "data:image/png;base64,..."
      }
    ]
  }
}
```

## Common Queries

### Find GitHub Repositories

```bash
firecrawl search "openai python library" --categories github --limit 10 -o .firecrawl/github-results.json --json
```

### Recent News

```bash
firecrawl search "artificial intelligence" --sources news --tbs qdr:d --limit 20 -o .firecrawl/news.json --json
```

### Academic / Research Papers

```bash
firecrawl search "transformer architecture" --categories research --limit 15 -o .firecrawl/research.json --json
```

### Stack Overflow Answers

```bash
firecrawl search "how to debug react hooks" --categories stackoverflow --limit 10 --scrape -o .firecrawl/stackoverflow.json --json
```

### Location-Specific Results

```bash
firecrawl search "best restaurants" --location "Austin, TX" --limit 20 -o .firecrawl/restaurants.json --json
```

## Tips

- **--scrape saves time:** Use it when you need full content. Don't search, then re-scrape URLs separately.
- **--tbs (time-based search) is powerful:** Use `qdr:d` for recent news, `qdr:h` for breaking developments.
- **Categories narrow scope:** Use github, stackoverflow, or research when you want specific content types.
- **Always save to `.firecrawl/`** to keep the workspace clean and avoid context bloat.
- **Use jq to extract URLs:** `jq -r '.data.web[].url' .firecrawl/search.json`

## Next Steps

After searching:
1. **Review results** with `jq` or by reading the output file
2. **Select URLs** you want to explore further
3. **Use [firecrawl-extract](../../firecrawl-extract/SKILL.md)** to scrape selected URLs for detailed content
