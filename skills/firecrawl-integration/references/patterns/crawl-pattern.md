# Pattern: Bulk Site Crawling

Extract content from many pages on a site. Crawl a section, crawl with depth limits, index for search.

## Use Case

- You need content from many pages on one site
- Pages are related (e.g., all under `/docs/`)
- Want to index, backup, or analyze a site section

## When to Use

✅ Documentation indexing
✅ Site backup/archival
✅ Content ingestion for RAG
✅ Site structure analysis
✅ Competitive content mapping

## Implementation

### Node.js

```typescript
import FirecrawlApp from "@firecrawl/sdk";

const app = new FirecrawlApp();

async function crawlDocsSite(baseUrl: string) {
  const result = await app.crawlUrl(baseUrl, {
    limit: 100,
    maxDepth: 3,
    includePaths: ["/docs"],
    excludePaths: ["/docs/archive", "/docs/private"],
    formats: ["markdown", "links"],
  });

  return result.data.map((page) => ({
    url: page.url,
    content: page.markdown,
    links: page.links,
  }));
}

// Usage
const pages = await crawlDocsSite("https://docs.example.com");
console.log(`Crawled ${pages.length} pages`);

// Index into a vector DB
for (const page of pages) {
  await vectorDb.add({
    id: page.url,
    content: page.content,
    metadata: { url: page.url },
  });
}
```

### Python

```python
import os
from firecrawl import FirecrawlApp

app = FirecrawlApp(api_key=os.getenv("FIRECRAWL_API_KEY"))

def crawl_docs_site(base_url: str) -> list:
    result = app.crawl_url(
        base_url,
        params={
            "limit": 100,
            "maxDepth": 3,
            "includePaths": ["/docs"],
            "excludePaths": ["/docs/archive", "/docs/private"],
            "formats": ["markdown", "links"],
        }
    )
    
    return [
        {
            "url": page["url"],
            "content": page["markdown"],
            "links": page.get("links", []),
        }
        for page in result["data"]
    ]

# Usage
pages = crawl_docs_site("https://docs.example.com")
print(f"Crawled {len(pages)} pages")

# Index into a vector DB
for page in pages:
    vector_db.add(
        id=page["url"],
        content=page["content"],
        metadata={"url": page["url"]},
    )
```

### cURL

```bash
curl -X POST https://api.firecrawl.dev/v1/crawl \
  -H "Authorization: Bearer $FIRECRAWL_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://docs.example.com",
    "limit": 100,
    "maxDepth": 3,
    "includePaths": ["/docs"],
    "excludePaths": ["/docs/archive"],
    "formats": ["markdown", "links"]
  }'
```

## Cost Estimation

- Crawl: ~1 credit per page
- With multiple formats: +0.2-0.5 credits per format

Example: 100 pages with markdown + links = ~120-150 credits

## Tips

- **Use `includePaths`** to limit crawl scope
- **Use `excludePaths`** to skip archive, translations, private sections
- **Set `limit`** appropriately (100-200 typical)
- **Set `maxDepth`** to prevent runaway crawls (default: 2, max: 10)
- **Cache results:** Store crawled content in a database
- **Incremental crawls:** Store last-crawled timestamp, only fetch new/updated pages

## Decision Tree

```
Need to crawl?
├─ Single page → Use scrape pattern
├─ Many pages, one site → Use this pattern (crawl)
├─ Many pages, many sites → Run multiple crawls in parallel
└─ Need interaction first → Use interact pattern, then crawl
```

## Error Handling

```typescript
try {
  const result = await app.crawlUrl(url, {
    limit: 100,
    maxDepth: 3,
  });

  // Handle partial results
  if (result.warnings) {
    console.warn("Some pages failed:", result.warnings);
  }

  console.log(`Successfully crawled ${result.data.length} pages`);
} catch (error) {
  if (error.status === 429) {
    console.log("Rate limited, use delays between crawls");
  } else {
    console.log("Crawl failed:", error.message);
  }
}
```

## Batch Crawling

For large-scale crawling:

```typescript
const sites = [
  "https://docs.example.com",
  "https://blog.example.com",
  "https://api.example.com",
];

const allPages = [];

for (const site of sites) {
  const pages = await crawlDocsSite(site);
  allPages.push(...pages);
  console.log(`Crawled ${site}: ${pages.length} pages`);
  
  // Respectful delay between crawls
  await new Promise((r) => setTimeout(r, 2000));
}

console.log(`Total: ${allPages.length} pages`);
```

## See Also

- [firecrawl-extract](../../firecrawl-extract/SKILL.md) — CLI crawl
- [scrape-pattern.md](scrape-pattern.md) — Single page extraction
- [interact-pattern.md](interact-pattern.md) — Crawl after interaction
