# Download: Bulk Site Downloads

Download an entire website (or section) to local files with organized directory structure. Combines map + scrape with automatic file organization.

## Command

```bash
firecrawl download "<url>" [options]
```

## Options

| Option | Description | Example |
|--------|-------------|---------|
| `--limit <n>` | Max pages to download | `--limit 100` |
| `--search <query>` | Filter URLs by search query | `--search "api"` |
| `--include-paths <paths>` | Only download matching paths | `--include-paths /docs,/api` |
| `--exclude-paths <paths>` | Skip matching paths | `--exclude-paths /zh,/ja` |
| `--allow-subdomains` | Include subdomain pages | `--allow-subdomains` |
| `-f, --format <formats>` | Output formats (same as scrape) | `--format markdown,links` |
| `--screenshot` | Capture screenshots | `--screenshot` |
| `--full-page-screenshot` | Full page screenshots | `--full-page-screenshot` |
| `--only-main-content` | Strip nav/footer | `--only-main-content` |
| `--include-tags <tags>` | Include only these HTML tags | `--include-tags h1,h2,p` |
| `--exclude-tags <tags>` | Exclude these tags | `--exclude-tags nav,script` |
| `--wait-for <ms>` | Wait for JS rendering | `--wait-for 2000` |
| `--delay <ms>` | Delay between requests | `--delay 500` |
| `-y` | Skip confirmation (for automation) | `-y` |

## Output Structure

Downloads create a local directory structure mirroring the site:

```
.firecrawl/
├── index.md          (homepage)
├── docs/
│   ├── index.md      (docs homepage)
│   ├── getting-started.md
│   ├── api/
│   │   ├── index.md
│   │   └── authentication.md
│   └── guides/
│       ├── quickstart.md
│       └── advanced.md
└── blog/
    ├── post-1.md
    ├── post-2.md
    └── post-3.md
```

With multiple formats:

```
.firecrawl/
├── docs/
│   ├── index.md           (markdown)
│   ├── index.links.json   (links)
│   ├── index.screenshot.png
│   └── getting-started.md
```

## Common Patterns

### Download Documentation Site

```bash
firecrawl download "https://docs.example.com" \
  --limit 100 \
  -y

# Files saved to .firecrawl/
```

### Download Specific Sections Only

```bash
firecrawl download "https://docs.example.com" \
  --include-paths "/api,/sdks" \
  --exclude-paths "/zh,/ja" \
  --limit 50 \
  -y
```

### Download with Screenshots

```bash
firecrawl download "https://example.com" \
  --include-paths "/products" \
  --screenshot \
  --limit 30 \
  -y

# Creates .png files alongside markdown
```

### Download Multiple Formats

```bash
firecrawl download "https://docs.example.com" \
  --format markdown,links \
  --limit 50 \
  -y

# Creates .md and .links.json files
```

### Download with Delays (Respectful)

```bash
firecrawl download "https://example.com" \
  --delay 500 \
  --limit 100 \
  -y

# 500ms delay between requests
```

### Download Blog Archive

```bash
firecrawl download "https://example.com/blog" \
  --include-paths "/blog" \
  --limit 200 \
  -y
```

## Processing Downloaded Files

### Search Downloaded Content

```bash
# Find all pages mentioning "authentication"
grep -r "authentication" .firecrawl/

# Find all H1 headings
grep -r "^# " .firecrawl/ | head -20
```

### Create an Index

```bash
# List all downloaded files
find .firecrawl -name "*.md" | sort

# Count total pages
find .firecrawl -name "*.md" | wc -l
```

### Extract Links

```bash
# Get all links from downloaded files (if using --format markdown,links)
find .firecrawl -name "*.links.json" -exec cat {} \; | jq -r '.[]' | sort | uniq
```

### Generate Table of Contents

```bash
# Create a TOC from markdown files
find .firecrawl -name "*.md" -exec grep "^# " {} + | sed 's|.firecrawl/||'
```

### Import into Vector DB

```bash
# Load all markdown into your vectorDB
for file in $(find .firecrawl -name "*.md"); do
  content=$(cat "$file")
  # Send to your indexing service
  curl -X POST your-index-service \
    -d "{\"path\": \"$file\", \"content\": $content}"
done
```

## Tips

- **Always use `-y` for automation:** Skips confirmation prompt
- **`--limit` prevents huge downloads:** Default is reasonable, but set explicitly
- **`--include-paths` scopes downloads:** Don't download entire site when you only need one section
- **Delay is respectful:** Use `--delay` to avoid hammering the server
- **`--only-main-content` reduces size:** Removes navigation, footer, sidebar clutter
- **Multiple formats = multiple files per page:** Plan disk space accordingly
- **Screenshots are large:** Only use if you need visual context
- **Check available disk space:** Large site downloads need space

## Comparison: Download vs Crawl vs Scrape

| Operation | Use Case | Output |
|-----------|----------|--------|
| **Scrape** | Single page | Markdown/HTML |
| **Crawl** | Many pages, JSON | Single JSON file with array |
| **Download** | Many pages, local files | Directory structure of files |

## When to Use Download

- ✅ Building offline documentation
- ✅ Backing up a site
- ✅ Importing into indexing/search system
- ✅ Processing with local tools
- ❌ Streaming results (use crawl instead)
- ❌ Real-time updates (use scrape on-demand)

## Troubleshooting

### Download is too slow

```bash
# Increase concurrency (be respectful!)
# Use multiple parallel downloads on different sections
firecrawl download "https://example.com/section1" --limit 50 -y &
firecrawl download "https://example.com/section2" --limit 50 -y &
wait
```

### Download is incomplete

```bash
# Check how many files downloaded
find .firecrawl -name "*.md" | wc -l

# Run again with higher limit
firecrawl download "https://example.com" --limit 500 -y
```

### Files are too large

```bash
# Use --only-main-content to reduce size
firecrawl download "https://example.com" \
  --only-main-content \
  --exclude-tags nav,footer,script \
  -y
```

## See Also

- [scrape.md](scrape.md) — Single page extraction
- [crawl.md](crawl.md) — Bulk extraction as JSON
- [interact.md](interact.md) — Browser interaction before download
