# Extraction Examples

Real-world examples of scraping, crawling, interacting, and downloading with Firecrawl.

## Scrape Examples

### Example 1: Extract Article Content

```bash
# Get clean markdown from a news article
firecrawl scrape "https://techcrunch.com/2026/04/22/ai-breakthrough/" \
  --only-main-content \
  -o .firecrawl/article.md

# Check the result
head -50 .firecrawl/article.md
```

### Example 2: Get Product Pricing

```bash
# Scrape pricing page
firecrawl scrape "https://stripe.com/pricing" \
  -o .firecrawl/stripe-pricing.md

# Ask a question (5 credits)
firecrawl scrape "https://stripe.com/pricing" \
  --query "What is the minimum monthly fee for Stripe?" \
  -o .firecrawl/pricing-answer.txt
```

### Example 3: Capture Screenshots

```bash
# Get both markdown and screenshot
firecrawl scrape "https://example.com/product-page" \
  --format markdown,screenshot \
  --json \
  -o .firecrawl/page-with-screenshot.json

# Extract the screenshot (base64)
jq '.screenshot' .firecrawl/page-with-screenshot.json > screenshot.b64
base64 -d screenshot.b64 > screenshot.png
```

### Example 4: Get Page Structure with Links

```bash
# Get markdown + all links on page
firecrawl scrape "https://docs.example.com/getting-started" \
  --format markdown,links \
  --json \
  -o .firecrawl/page-with-links.json

# Extract just links
jq '.links[]' .firecrawl/page-with-links.json | head -10
```

### Example 5: Wait for JavaScript Content

```bash
# SPA or JS-heavy page
firecrawl scrape "https://app.example.com/dashboard" \
  --wait-for 3000 \
  -o .firecrawl/dashboard.md
```

## Crawl Examples

### Example 1: Crawl Documentation

```bash
# Crawl all /docs/ pages with limit
firecrawl crawl "https://docs.firecrawl.dev" \
  --include-paths /docs \
  --limit 100 \
  --wait \
  -o .firecrawl/firecrawl-docs.json

# Count pages crawled
jq '.data | length' .firecrawl/firecrawl-docs.json

# Extract all URLs
jq -r '.data[].url' .firecrawl/firecrawl-docs.json | head -20
```

### Example 2: Crawl Blog Archive

```bash
# Get all blog posts
firecrawl crawl "https://example.com" \
  --include-paths "/blog" \
  --exclude-paths "/blog/author,/blog/category" \
  --limit 50 \
  --wait \
  -o .firecrawl/blog.json

# Find posts mentioning a topic
jq '.data[] | select(.markdown | contains("authentication"))' .firecrawl/blog.json
```

### Example 3: Crawl API Docs with Links

```bash
# Get API docs with link structure
firecrawl crawl "https://api.example.com/docs" \
  --format markdown,links \
  --limit 50 \
  --wait \
  -o .firecrawl/api-docs.json

# Get unique external links
jq '.data[].links[]' .firecrawl/api-docs.json | grep -v "api.example.com" | sort | uniq
```

### Example 4: Respectful Crawl with Delays

```bash
# Add delay between requests to be respectful
firecrawl crawl "https://example.com" \
  --delay 1000 \
  --max-concurrency 2 \
  --limit 100 \
  --wait \
  -o .firecrawl/crawl-respectful.json
```

### Example 5: Crawl with Screenshots

```bash
# Crawl product pages with visual capture
firecrawl crawl "https://example.com" \
  --include-paths "/products" \
  --format markdown,screenshot \
  --limit 30 \
  --wait \
  -o .firecrawl/products.json

# Extract screenshot URLs
jq '.data[].screenshot' .firecrawl/products.json | head -3
```

## Interact Examples

### Example 1: Login and Extract Dashboard Data

```bash
# 1. Scrape login page with profile
firecrawl scrape "https://app.example.com/login" --profile myapp

# 2. Fill login form
firecrawl interact --prompt "Fill email field with user@example.com"
firecrawl interact --prompt "Fill password field with mypassword123"
firecrawl interact --prompt "Click the login button"

# 3. Extract authenticated data
firecrawl interact --prompt "Wait 2 seconds for dashboard to load"
firecrawl interact --prompt "Get all dashboard metrics as JSON"

# 4. Stop session
firecrawl interact stop
```

### Example 2: Handle Pagination

```bash
# Scrape first page
firecrawl scrape "https://example.com/products?page=1"

# Collect results across pages
firecrawl interact --prompt "Extract all product names and prices from page 1"

for page in {2..5}; do
  firecrawl interact --prompt "Click next page button"
  firecrawl interact --prompt "Wait for page to load"
  firecrawl interact --prompt "Extract all product names and prices"
done

firecrawl interact stop
```

### Example 3: Fill and Submit Form

```bash
# Scrape form
firecrawl scrape "https://example.com/contact"

# Fill form
firecrawl interact --prompt "Fill name field with 'Alice Smith'"
firecrawl interact --prompt "Fill email with 'alice@example.com'"
firecrawl interact --prompt "Fill message with 'Hello, I need support'"

# Submit
firecrawl interact --prompt "Click submit button"

# Get confirmation
firecrawl interact --prompt "Extract the confirmation message"

firecrawl interact stop
```

### Example 4: Filter with Dropdowns

```bash
# Scrape page with filters
firecrawl scrape "https://example.com/search"

# Interact with dropdown
firecrawl interact --prompt "Click the category dropdown"
firecrawl interact --prompt "Select 'Electronics' from dropdown"
firecrawl interact --prompt "Wait for results to update"

# Extract filtered results
firecrawl interact --prompt "Get all product titles from filtered results as JSON array"

firecrawl interact stop
```

### Example 5: Multi-Step Workflow

```bash
# Step 1: Login with profile
firecrawl scrape "https://app.example.com/login" --profile reports

firecrawl interact --prompt "Authenticate with OAuth"
# (User completes OAuth flow)

# Step 2: Navigate and filter
firecrawl interact --prompt "Click Reports menu"
firecrawl interact --prompt "Select date range 'Last 30 Days'"
firecrawl interact --prompt "Click 'Generate Report'"

# Step 3: Wait for generation
firecrawl interact --prompt "Wait 5 seconds for report generation"

# Step 4: Extract
firecrawl interact --prompt "Get report data as CSV-formatted text"

# Step 5: Cleanup
firecrawl interact stop
```

## Download Examples

### Example 1: Backup Documentation

```bash
# Download entire docs site
firecrawl download "https://docs.example.com" \
  --limit 200 \
  -y

# Verify download
find .firecrawl -name "*.md" | wc -l

# Search in downloaded docs
grep -r "authentication" .firecrawl/ | head -5
```

### Example 2: Download Specific Sections

```bash
# Download only API docs, skip translations
firecrawl download "https://docs.example.com" \
  --include-paths "/api" \
  --exclude-paths "/zh,/ja,/fr" \
  --limit 50 \
  -y

# Create index
find .firecrawl -name "*.md" | sort > .firecrawl/INDEX.txt
```

### Example 3: Download with Screenshots

```bash
# Download product pages with visuals
firecrawl download "https://example.com" \
  --include-paths "/products" \
  --screenshot \
  --limit 30 \
  -y

# Check screenshots
find .firecrawl -name "*.png" | head -5
```

### Example 4: Download for Offline Processing

```bash
# Download and save multiple formats
firecrawl download "https://docs.example.com" \
  --format markdown,links \
  --only-main-content \
  --limit 100 \
  -y

# Process: extract all links for link checking
find .firecrawl -name "*.links.json" -exec cat {} \; | jq -r '.[]' | sort | uniq > all-links.txt

# Verify links
while read url; do
  status=$(curl -s -o /dev/null -w "%{http_code}" "$url")
  echo "$url: $status"
done < all-links.txt
```

### Example 5: Download for Import to Search Engine

```bash
# Download with all content
firecrawl download "https://docs.example.com" \
  --format markdown \
  --limit 200 \
  -y

# Prepare for indexing
for file in $(find .firecrawl -name "*.md"); do
  # Extract metadata (URL, title, content)
  url=$(echo "$file" | sed 's|\.firecrawl/||' | sed 's|\.md||' | sed 's|_|/|g')
  title=$(head -1 "$file" | sed 's|^# ||')
  
  # Send to search engine
  jq -n \
    --arg path "$url" \
    --arg title "$title" \
    --arg content "$(cat "$file")" \
    '{path: $path, title: $title, content: $content}' \
    | curl -X POST "http://localhost:9200/docs/_doc" \
      -H 'Content-Type: application/json' \
      -d @-
done
```

## Workflow Combination Examples

### Complete Content Intelligence Pipeline

```bash
# 1. DISCOVERY: Find competitor pages
firecrawl search "Competitor X pricing features" --scrape -o .firecrawl/competitor-search.json --json

# 2. EXTRACTION: Scrape the landing page
topurl=$(jq -r '.data.web[0].url' .firecrawl/competitor-search.json)
firecrawl scrape "$topurl" --format markdown,links -o .firecrawl/landing.json --json

# 3. CRAWL: Get all pages on their site
firecrawl crawl "$topurl" --limit 50 --wait -o .firecrawl/full-site.json

# 4. DOWNLOAD: Backup for later analysis
domain=$(echo "$topurl" | sed 's|https://||' | sed 's|/.*||')
firecrawl download "$topurl" --limit 100 -y

# 5. PROCESS: Analyze collected data
jq '.data | length' .firecrawl/full-site.json  # Pages crawled
grep -r "pricing\|plans\|enterprise" .firecrawl/ | wc -l  # Mentions of pricing
```

### Authentication + Crawl + Export

```bash
# 1. Setup authenticated session
firecrawl scrape "https://app.example.com/dashboard" --profile authenticated

# Interact to authenticate
firecrawl interact --prompt "Complete OAuth flow"

# 2. Crawl authenticated area
firecrawl interact --prompt "Navigate to /reports"
firecrawl crawl "https://app.example.com/reports" \
  --limit 100 \
  --wait \
  -o .firecrawl/reports.json

# 3. Extract and export
jq '.data[].markdown' .firecrawl/reports.json > all-reports.txt
```

## Tips for Chaining Operations

- **Scrape + interact sequence:** Scrape first, then interact for follow-up actions
- **Multiple URLs from search:** Use `jq` to extract URLs, then process with scrape/crawl
- **Profiles for auth:** Set up once, reuse across multiple operations
- **File naming:** Use consistent naming (`.firecrawl/operation-description.ext`)
- **Incremental downloads:** Download in batches to avoid timeouts on very large sites
