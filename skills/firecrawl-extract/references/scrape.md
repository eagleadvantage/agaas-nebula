# Scrape: Detailed Options

Extract clean markdown, HTML, or structured data from one or more URLs.

## Command

```bash
firecrawl scrape "<url>" [options]
```

## Options

| Option | Description | Example |
|--------|-------------|---------|
| `-f, --format <formats>` | Output format(s): markdown, html, rawHtml, links, screenshot, json | `--format markdown,links` |
| `-Q, --query <prompt>` | Ask a question about page content (5 credits) | `--query "What is the price?"` |
| `-H` | Include HTTP headers in output | `-H` |
| `--only-main-content` | Strip nav, footer, sidebar - main content only | `--only-main-content` |
| `--wait-for <ms>` | Wait for JS rendering (milliseconds) | `--wait-for 3000` |
| `--include-tags <tags>` | Only include these HTML tags | `--include-tags "h1,h2,p,code"` |
| `--exclude-tags <tags>` | Exclude these HTML tags | `--exclude-tags "nav,footer,script"` |
| `--timeout <seconds>` | Request timeout (default: 30) | `--timeout 60` |
| `--screenshot` | Capture a screenshot | `--screenshot` |
| `--full-page-screenshot` | Capture full page (may be very large) | `--full-page-screenshot` |
| `--profile <name>` | Use a named browser profile (for auth state) | `--profile my-authenticated-session` |
| `--no-save-changes` | Use profile but don't save changes | `--profile auth --no-save-changes` |
| `-o, --output <path>` | Output file path | `-o .firecrawl/page.md` |
| `--json` | Output as JSON | `--json` |

## Format Reference

| Format | Use Case | Output |
|--------|----------|--------|
| `markdown` | Default, readable text | Clean markdown |
| `html` | Preserve structure | Clean HTML |
| `rawHtml` | Unmodified HTML | Original HTML unchanged |
| `links` | All hyperlinks on page | JSON array of links |
| `screenshot` | Visual capture | Base64 PNG |
| `json` | Structured output | JSON with all fields |

## Output Examples

### Single format (plain output)

```bash
firecrawl scrape "https://example.com" -o page.md
# Output: plain text markdown
```

### Multiple formats (JSON)

```bash
firecrawl scrape "https://example.com" --format markdown,links --json -o page.json
# Output: JSON object with markdown and links arrays
```

## Common Patterns

### Get Markdown from a Page

```bash
firecrawl scrape "https://example.com/article" -o .firecrawl/article.md
```

### Get Main Content Only (Articles, Blog Posts)

```bash
firecrawl scrape "https://medium.com/@user/article-title" \
  --only-main-content \
  -o .firecrawl/article-clean.md
```

### Scrape with Links

```bash
firecrawl scrape "https://docs.example.com" \
  --format markdown,links \
  --json \
  -o .firecrawl/docs-with-links.json

# Extract just the links
jq '.links[]' .firecrawl/docs-with-links.json
```

### Wait for JavaScript to Render

```bash
firecrawl scrape "https://app.example.com/dashboard" \
  --wait-for 3000 \
  -o .firecrawl/dashboard.md
```

### Capture Screenshots

```bash
firecrawl scrape "https://example.com" \
  --screenshot \
  --format markdown,screenshot \
  --json \
  -o .firecrawl/page-with-screenshot.json
```

### Ask a Question About the Page

```bash
# Cost: 5 credits per query
firecrawl scrape "https://stripe.com/pricing" \
  --query "What is the monthly cost for processing $10,000?" \
  -o .firecrawl/pricing-answer.txt
```

### Scrape Multiple URLs (Concurrent)

```bash
firecrawl scrape \
  https://example.com \
  https://example.com/blog \
  https://example.com/docs \
  --json \
  -o .firecrawl/multi.json

# Each URL is saved separately by default
# Check concurrency limit: firecrawl --status
```

### Authenticated Scraping with Profile

```bash
# First scrape: save authenticated state
firecrawl scrape "https://app.example.com/login" \
  --profile my-app

# Interact to login (use firecrawl-extract interact)
firecrawl interact --prompt "Enter email test@example.com and password secret123"

# Later scrape: reuse authenticated profile
firecrawl scrape "https://app.example.com/dashboard" \
  --profile my-app \
  --no-save-changes
```

## Tips

- **Prefer scrape over `--query`:** Scrape full content, then grep/search yourself. Use `--query` only for targeted answers.
- **`--only-main-content` is great for articles:** Removes nav, footer, sidebar noise.
- **Single format outputs raw content:** `--format markdown` outputs plain text. Multiple formats output JSON.
- **Always quote URLs:** Shell interprets `?`, `&`, etc. as special characters.
- **Save to `.firecrawl/`:** Keeps workspace clean.
- **Check concurrency:** `firecrawl --status` shows your concurrent scrape limit.
- **Profiles persist auth:** Use `--profile <name>` to save cookies and login state.

## Next Steps

- If scrape failed or didn't get the content you needed, try [interact](interact.md)
- For many pages, use [crawl.md](crawl.md)
- To save locally, use [download.md](download.md)
