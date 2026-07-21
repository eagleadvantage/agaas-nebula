# Search and Map Examples

## Real-World Search Examples

### Example 1: Finding Recent News on a Topic

Goal: Get latest news articles on a specific topic.

```bash
# Search for recent AI news
firecrawl search "generative AI policy 2026" \
  --sources news \
  --tbs qdr:d \
  --limit 10 \
  --scrape \
  -o .firecrawl/ai-policy-news.json \
  --json

# Extract URLs from results
jq -r '.data.web[].url' .firecrawl/ai-policy-news.json

# Extract titles and snippets
jq -r '.data.web[] | "\(.title)\n\(.url)\n"' .firecrawl/ai-policy-news.json
```

### Example 2: Finding GitHub Repositories

Goal: Discover open-source projects related to a topic.

```bash
# Search for Python OAuth libraries on GitHub
firecrawl search "oauth python library" \
  --categories github \
  --limit 15 \
  -o .firecrawl/github-oauth.json \
  --json

# Extract repository URLs
jq -r '.data.web[].url' .firecrawl/github-oauth.json | head -5
```

### Example 3: Finding Stack Overflow Solutions

Goal: Find answers to a common coding problem.

```bash
# Search Stack Overflow for async/await patterns
firecrawl search "async await error handling javascript" \
  --categories stackoverflow \
  --limit 10 \
  --scrape \
  -o .firecrawl/stackoverflow-async.json \
  --json

# Extract the top answer with full content
jq '.data.web[0]' .firecrawl/stackoverflow-async.json | jq -r '.content' | head -100
```

### Example 4: Research Paper Discovery

Goal: Find academic papers on a topic.

```bash
# Search for papers on transformer attention mechanisms
firecrawl search "attention mechanisms transformers" \
  --categories research \
  --limit 20 \
  -o .firecrawl/research-papers.json \
  --json

# List all found papers
jq -r '.data.web[] | "\(.title)\n\(.url)"' .firecrawl/research-papers.json
```

## Real-World Map Examples

### Example 1: Explore a Documentation Site

Goal: Discover what documentation exists before reading it.

```bash
# Map the Firecrawl docs
firecrawl map "https://docs.firecrawl.dev" \
  --json \
  -o .firecrawl/firecrawl-docs-map.json

# Count total pages
jq '.urls | length' .firecrawl/firecrawl-docs-map.json

# Find all API reference pages
jq -r '.urls[] | select(contains("api"))' .firecrawl/firecrawl-docs-map.json
```

### Example 2: Locate a Specific Section

Goal: Find pricing/billing pages before scraping.

```bash
# Find all pricing pages on a site
firecrawl map "https://stripe.com" \
  --search "pricing" \
  -o .firecrawl/stripe-pricing.txt

# Find all billing/account pages
firecrawl map "https://stripe.com" \
  --search "billing\|account" \
  -o .firecrawl/stripe-account.txt

# View results
cat .firecrawl/stripe-pricing.txt
```

### Example 3: Site Structure Before Crawling

Goal: Understand site structure to decide what to crawl.

```bash
# Map a large site with limit
firecrawl map "https://en.wikipedia.org" \
  --limit 500 \
  --json \
  -o .firecrawl/wikipedia-sample.json

# Find all article links
jq -r '.urls[] | select(contains("/wiki/"))' .firecrawl/wikipedia-sample.json | head -20

# Next: decide which sections to crawl
```

### Example 4: Discover Subdomain Structure

Goal: Find all subdomains and their content.

```bash
# Include subdomains in discovery
firecrawl map "https://example.com" \
  --include-subdomains \
  --json \
  -o .firecrawl/example-all-domains.json

# Separate by domain
jq -r '.urls[]' .firecrawl/example-all-domains.json | sed 's|https://||' | sed 's|/.*||' | sort | uniq

# Next: decide which subdomain to focus on
```

## Workflow Examples

### Workflow: Research a Company

1. **Search for company info:**
   ```bash
   firecrawl search "Anthropic company overview" --scrape -o .firecrawl/anthropic-search.json --json
   ```

2. **Extract main website URL:**
   ```bash
   jq -r '.data.web[0].url' .firecrawl/anthropic-search.json
   ```

3. **Map their website:**
   ```bash
   firecrawl map "https://www.anthropic.com" --json -o .firecrawl/anthropic-map.json
   ```

4. **Find specific sections:**
   ```bash
   jq -r '.urls[] | select(contains("about") or contains("careers"))' .firecrawl/anthropic-map.json
   ```

5. **Next: Scrape selected pages** using [firecrawl-extract](../../firecrawl-extract/SKILL.md)

### Workflow: Monitor Competitor Updates

1. **Search for recent news:**
   ```bash
   firecrawl search "Competitor X new product announcement" --sources news --tbs qdr:d --scrape -o .firecrawl/competitor-news.json --json
   ```

2. **Extract URLs and publish dates:**
   ```bash
   jq -r '.data.web[] | "\(.title)\n\(.url)"' .firecrawl/competitor-news.json
   ```

3. **Scrape detailed articles** using [firecrawl-extract](../../firecrawl-extract/SKILL.md)

4. **Repeat daily** to monitor new announcements

### Workflow: Build a Knowledge Base

1. **Map a documentation site:**
   ```bash
   firecrawl map "https://docs.example.com" --json -o .firecrawl/docs-map.json
   ```

2. **Get all documentation URLs:**
   ```bash
   jq -r '.urls[]' .firecrawl/docs-map.json | head -50 > /tmp/urls-to-scrape.txt
   ```

3. **Scrape each URL** using [firecrawl-extract](../../firecrawl-extract/SKILL.md) crawl command

4. **Index the content** in your application (vector DB, search index, etc.)

## Tips and Tricks

### Extract Unique Domains from Search Results

```bash
jq -r '.data.web[].url' .firecrawl/search-results.json | sed 's|https://||' | sed 's|/.*||' | sort | uniq
```

### Count Results

```bash
# Count search results
jq '.data.web | length' .firecrawl/search.json

# Count mapped URLs
jq '.urls | length' .firecrawl/map.json
```

### Filter by Domain

```bash
# Find all GitHub results
jq -r '.data.web[] | select(.url | contains("github.com")) | .url' .firecrawl/search.json

# Find all Medium articles
jq -r '.data.web[] | select(.url | contains("medium.com")) | .url' .firecrawl/search.json
```

### Combine Search and Map Results

```bash
# 1. Search for a topic
firecrawl search "Kubernetes networking" --limit 5 -o .firecrawl/k8s-search.json --json

# 2. Extract top URL
topurl=$(jq -r '.data.web[0].url' .firecrawl/k8s-search.json)

# 3. Map that site
firecrawl map "$topurl" --limit 100 -o .firecrawl/k8s-site-map.json --json

# 4. Find networking-related pages
jq -r '.urls[] | select(contains("network"))' .firecrawl/k8s-site-map.json
```
