# Map: Detailed Options

Discover and list URLs on a website. Find specific pages or get a complete site map.

## Command

```bash
firecrawl map "<url>" [options]
```

## Options

| Option | Description | Example |
|--------|-------------|---------|
| `--limit <n>` | Max number of URLs to return | `--limit 500` |
| `--search <query>` | Filter URLs by search query | `--search "authentication"` |
| `--sitemap <mode>` | Sitemap handling: include, skip, only | `--sitemap include` |
| `--include-subdomains` | Include URLs from subdomains | `--include-subdomains` |
| `--json` | Output as JSON (default: text) | `--json` |
| `-o, --output <path>` | Output file path | `-o .firecrawl/urls.json` |

## Sitemap Modes

- **include** (default): Use sitemap.xml if available, supplement with crawled URLs
- **skip**: Ignore sitemap.xml, use crawled discovery only
- **only**: Use sitemap.xml exclusively

## Output Format

### Text Output (default)

```
https://example.com/
https://example.com/about
https://example.com/docs/api
https://example.com/docs/guides
https://example.com/blog
...
```

### JSON Output

```json
{
  "urls": [
    "https://example.com/",
    "https://example.com/about",
    "https://example.com/docs/api",
    "https://example.com/docs/guides"
  ],
  "totalFound": 247,
  "totalReturned": 100
}
```

## Common Patterns

### Find API Documentation Pages

```bash
firecrawl map "https://docs.example.com" --search "api" -o .firecrawl/api-pages.txt
```

### Get All URLs on a Site (With Limit)

```bash
firecrawl map "https://docs.example.com" --limit 1000 --json -o .firecrawl/site-structure.json
```

### Include Subdomains

```bash
firecrawl map "https://example.com" --include-subdomains --limit 500 --json -o .firecrawl/all-domains.json
```

### Find Specific Sections

```bash
# Find all pricing pages
firecrawl map "https://example.com" --search "pricing" -o .firecrawl/pricing-pages.txt

# Find all blog posts
firecrawl map "https://example.com/blog" --search "post" --limit 200 -o .firecrawl/blog-urls.txt

# Find all documentation sections
firecrawl map "https://docs.example.com" --search "guide" -o .firecrawl/guides.txt
```

### Discover Before Crawling

```bash
# 1. Map the site to see what's available
firecrawl map "https://docs.example.com" --json -o .firecrawl/full-map.json

# 2. Search for a specific section
firecrawl map "https://docs.example.com" --search "sdks" -o .firecrawl/sdk-pages.txt

# 3. Next: Use firecrawl-extract to crawl the SDK documentation section
```

## Tips

- **Map + scrape combo:** Use `map --search` to find the right URL, then `scrape` that specific URL.
- **Always output to `.firecrawl/`** to keep workspace clean.
- **Use `wc -l` to count results:** `wc -l .firecrawl/urls.txt`
- **Use `grep` to filter output:** `grep "/api" .firecrawl/urls.txt`
- **Combine with jq for JSON processing:** `jq '.urls | length' .firecrawl/site-structure.json`
- **Sitemap mode:** Use `--sitemap include` for most sites. Use `--sitemap only` if you trust the sitemap.xml completely.

## Next Steps

After mapping:
1. **Review discovered URLs** with grep, wc, or jq
2. **Select the URLs or sections** you want to extract
3. **Use [firecrawl-extract](../../firecrawl-extract/SKILL.md)** to scrape specific pages or crawl a section
