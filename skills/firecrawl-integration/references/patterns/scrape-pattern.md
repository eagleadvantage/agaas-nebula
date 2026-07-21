# Pattern: Single-Page Extraction

Extract content from a known URL. Return clean markdown, structured data, or answers to questions.

## Use Case

- URL is provided by user or from your data
- You need content from one page
- Page is static or JS-rendered
- Return markdown, links, or ask a specific question

## When to Use

✅ Content enrichment
✅ Page summarization
✅ Metadata extraction
✅ Monitoring specific pages
✅ Structured data extraction

## Implementation

### Node.js

```typescript
import FirecrawlApp from "@firecrawl/sdk";

const app = new FirecrawlApp();

async function extractContent(url: string) {
  const result = await app.scrapeUrl(url, {
    formats: ["markdown", "links"],
    onlyMainContent: true,
    waitFor: 2000, // Wait for JS
  });

  return {
    content: result.markdown,
    links: result.links,
    metadata: result.metadata,
  };
}

// With question
async function askAboutPage(url: string, question: string) {
  const result = await app.scrapeUrl(url, {
    formats: ["markdown"],
    onlyMainContent: true,
    query: question, // 5 credits
  });

  return result.answer;
}

// Usage
const content = await extractContent("https://docs.example.com/api");
console.log(content.markdown);

const price = await askAboutPage(
  "https://example.com/pricing",
  "What is the enterprise plan price?"
);
```

### Python

```python
import os
from firecrawl import FirecrawlApp

app = FirecrawlApp(api_key=os.getenv("FIRECRAWL_API_KEY"))

def extract_content(url: str) -> dict:
    result = app.scrape_url(
        url,
        params={
            "formats": ["markdown", "links"],
            "onlyMainContent": True,
            "waitFor": 2000,
        }
    )
    
    return {
        "content": result["markdown"],
        "links": result.get("links", []),
        "metadata": result.get("metadata", {}),
    }

def ask_about_page(url: str, question: str) -> str:
    result = app.scrape_url(
        url,
        params={
            "formats": ["markdown"],
            "onlyMainContent": True,
            "query": question,  # 5 credits
        }
    )
    
    return result.get("answer", "")

# Usage
content = extract_content("https://docs.example.com/api")
print(content["content"])

price = ask_about_page(
    "https://example.com/pricing",
    "What is the enterprise plan price?"
)
```

### cURL

```bash
# Basic scrape
curl -X POST https://api.firecrawl.dev/v1/scrape \
  -H "Authorization: Bearer $FIRECRAWL_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com/page",
    "formats": ["markdown", "links"],
    "onlyMainContent": true
  }'

# With question (5 credits)
curl -X POST https://api.firecrawl.dev/v1/scrape \
  -H "Authorization: Bearer $FIRECRAWL_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com/pricing",
    "formats": ["markdown"],
    "query": "What is the enterprise plan price?"
  }'
```

## Cost

- Basic scrape: ~1 credit per page
- With `query`: +5 credits (6 total)
- Multiple URLs: 1 credit per URL (concurrent)

## Decision Tree

```
Do you have the URL?
├─ YES, one URL → Use this pattern (scrape)
├─ YES, many URLs → Use crawl pattern
└─ NO → Use search pattern first
```

## Tips

- **`onlyMainContent: true`** for articles, blog posts, news
- **`waitFor: 2000`** for JS-heavy sites (SPA, dynamic content)
- **Use `query` sparingly:** Only when you need one targeted answer
- **Cache results:** Store markdown locally to avoid re-scraping
- **Multiple formats → JSON:** Using `formats: ["markdown", "links"]` returns a JSON object
- **Stream content:** For very large pages, consider processing chunks

## Error Handling

```typescript
try {
  const result = await app.scrapeUrl(url, {
    formats: ["markdown"],
    timeout: 30,
  });
} catch (error) {
  if (error.status === 404) {
    console.log("Page not found");
  } else if (error.status === 429) {
    console.log("Rate limited, retry later");
  } else {
    console.log("Scrape failed:", error.message);
  }
}
```

## See Also

- [firecrawl-extract](../../firecrawl-extract/SKILL.md) — CLI scrape
- [search-pattern.md](search-pattern.md) — Find URLs first
- [crawl-pattern.md](crawl-pattern.md) — Extract many URLs
