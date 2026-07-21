# Pattern: Search Discovery

Find pages via web search, optionally extract content, and rank results.

## Use Case

- User asks a question
- You need to find pages (don't have URLs yet)
- Optionally scrape the results for full content
- Return ranked sources with summaries

## When to Use

✅ Q&A features
✅ Research assistants
✅ Competitive intelligence
✅ Source discovery
✅ Trend monitoring

## Implementation

### Node.js

```typescript
import FirecrawlApp from "@firecrawl/sdk";

const app = new FirecrawlApp();

async function discoverSources(query: string) {
  const result = await app.search(query, {
    limit: 10,
    scrape: true, // Also get full content
  });

  // Return ranked results
  return result.data.web.map((item) => ({
    title: item.title,
    url: item.url,
    snippet: item.snippet,
    content: item.content, // Full markdown if scrape: true
  }));
}

// Usage
const sources = await discoverSources("How to implement OAuth 2.0?");
sources.forEach((s) => {
  console.log(`${s.title}\n${s.url}\n${s.snippet}\n`);
});
```

### Python

```python
import os
from firecrawl import FirecrawlApp

app = FirecrawlApp(api_key=os.getenv("FIRECRAWL_API_KEY"))

def discover_sources(query: str) -> list:
    result = app.search(
        query,
        limit=10,
        scrape=True,  # Also get full content
    )
    
    return [
        {
            "title": item["title"],
            "url": item["url"],
            "snippet": item["snippet"],
            "content": item.get("content"),  # Full markdown if scrape=True
        }
        for item in result["data"]["web"]
    ]

# Usage
sources = discover_sources("How to implement OAuth 2.0?")
for s in sources:
    print(f"{s['title']}\n{s['url']}\n{s['snippet']}\n")
```

### cURL

```bash
curl -X POST https://api.firecrawl.dev/v1/search \
  -H "Authorization: Bearer $FIRECRAWL_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "How to implement OAuth 2.0?",
    "limit": 10,
    "scrape": true
  }' | jq '.data.web[] | {title, url, snippet}'
```

## Cost

- Search: ~1 credit per query
- With scrape: +1 credit per page scraped

Total cost: 1 + (10 * 1) = ~11 credits for a typical 10-result search with scraping

## Tips

- **Scrape selectively:** Don't scrape all results if you only need snippets
- **Limit results:** 10-20 results is usually sufficient
- **Cache results:** Store results locally to avoid re-searching
- **Filter by source:** Use categories like `github`, `stackoverflow`, `reddit` if available

## See Also

- [firecrawl-discovery](../../firecrawl-discovery/SKILL.md) — CLI version
- [scrape-pattern.md](scrape-pattern.md) — Extract content after discovering URLs
