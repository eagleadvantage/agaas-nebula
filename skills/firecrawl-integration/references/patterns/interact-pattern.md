# Pattern: Browser Interaction & Multi-Step Workflows

Scrape a page, then interact with it (clicks, forms, pagination). Extract content that requires browser actions.

## Use Case

- Page requires clicks, form fills, or navigation
- Content is behind JavaScript interaction
- Multi-step flow: login, navigate, extract
- Pagination or dynamic filtering needed

## When to Use

✅ Login flows + authenticated content extraction
✅ Form submission and result extraction
✅ Pagination handling (next page, load more)
✅ Dropdown filters and faceted search
✅ Multi-step workflows

## Implementation

### Node.js

```typescript
import FirecrawlApp from "@firecrawl/sdk";

const app = new FirecrawlApp();

async function extractWithInteraction(url: string) {
  // Step 1: Scrape the initial page
  const scrapeResult = await app.scrapeUrl(url, {
    formats: ["markdown"],
    profile: "my-session", // Save auth state if needed
  });

  // Step 2: Interact with the page
  const interactResult = await app.interactUrl(url, {
    prompt: "Click the 'Load More' button",
    scrapeId: scrapeResult.id, // Use the scrape session
  });

  // Step 3: Extract results
  const finalResult = await app.interactUrl(url, {
    prompt: "Extract all product names and prices as JSON",
    scrapeId: scrapeResult.id,
  });

  return finalResult;
}

// Multi-step workflow: Login + Extract
async function loginAndExtract(baseUrl: string) {
  // Step 1: Scrape login page with profile
  await app.scrapeUrl(`${baseUrl}/login`, {
    profile: "authenticated",
  });

  // Step 2: Interact - Fill login form
  await app.interactUrl(`${baseUrl}/login`, {
    prompt: "Fill email field with user@example.com",
  });

  await app.interactUrl(`${baseUrl}/login`, {
    prompt: "Fill password with mypassword",
  });

  await app.interactUrl(`${baseUrl}/login`, {
    prompt: "Click login button",
  });

  // Step 3: Navigate to authenticated area
  await app.interactUrl(`${baseUrl}/dashboard`, {
    prompt: "Wait 2 seconds for dashboard to load",
  });

  // Step 4: Extract authenticated data
  const result = await app.interactUrl(`${baseUrl}/dashboard`, {
    prompt: "Extract all dashboard metrics as JSON",
  });

  return result;
}

// Usage
const data = await extractWithInteraction("https://example.com/products");
console.log(data);

const dashboardData = await loginAndExtract("https://app.example.com");
console.log(dashboardData);
```

### Python

```python
import os
from firecrawl import FirecrawlApp

app = FirecrawlApp(api_key=os.getenv("FIRECRAWL_API_KEY"))

def extract_with_interaction(url: str) -> dict:
    # Step 1: Scrape the initial page
    scrape_result = app.scrape_url(
        url,
        params={"formats": ["markdown"], "profile": "my-session"}
    )
    
    # Step 2: Interact - Click button
    interact_result = app.interact_url(
        url,
        prompt="Click the 'Load More' button",
        scrape_id=scrape_result.get("id"),
    )
    
    # Step 3: Extract results
    final_result = app.interact_url(
        url,
        prompt="Extract all product names and prices as JSON",
        scrape_id=scrape_result.get("id"),
    )
    
    return final_result

def login_and_extract(base_url: str) -> dict:
    # Step 1: Scrape login page with profile
    app.scrape_url(f"{base_url}/login", params={"profile": "authenticated"})
    
    # Step 2: Fill login form
    app.interact_url(f"{base_url}/login", prompt="Fill email with user@example.com")
    app.interact_url(f"{base_url}/login", prompt="Fill password with mypassword")
    app.interact_url(f"{base_url}/login", prompt="Click login button")
    
    # Step 3: Navigate and extract
    app.interact_url(f"{base_url}/dashboard", prompt="Wait 2 seconds")
    
    result = app.interact_url(
        f"{base_url}/dashboard",
        prompt="Extract all metrics as JSON",
    )
    
    return result

# Usage
data = extract_with_interaction("https://example.com/products")
print(data)

dashboard_data = login_and_extract("https://app.example.com")
print(dashboard_data)
```

### cURL

```bash
# Step 1: Scrape initial page
curl -X POST https://api.firecrawl.dev/v1/scrape \
  -H "Authorization: Bearer $FIRECRAWL_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/search"}'

# Note the scrape_id from response

# Step 2: Interact with the page
curl -X POST https://api.firecrawl.dev/v1/interact \
  -H "Authorization: Bearer $FIRECRAWL_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com/search",
    "scrape_id": "SCRAPE_ID_FROM_ABOVE",
    "prompt": "Click the search button"
  }'

# Step 3: Extract results
curl -X POST https://api.firecrawl.dev/v1/interact \
  -H "Authorization: Bearer $FIRECRAWL_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com/search",
    "scrape_id": "SCRAPE_ID_FROM_ABOVE",
    "prompt": "Extract all results as JSON"
  }'
```

## Cost

- Scrape: ~1 credit
- Interact: ~5 credits per action
- Total for login + extract: 1 + 15 = ~16 credits (3 interact steps)

## Tips

- **Always scrape first:** `interact` requires a scrape session ID
- **Scrape ID is automatic:** Last scrape ID is used by default
- **Use profiles for auth:** Profiles persist cookies/session across requests
- **Natural language works well:** Prompts are usually clearer than code
- **Keep interactions focused:** One action per interact call
- **Profiles enable reuse:** Set up once, reuse for authenticated sessions

## Profiles for Authentication

```typescript
// Set up authenticated session
await app.scrapeUrl("https://app.example.com/login", {
  profile: "authenticated",
});

// Authenticate (fill forms, click, etc.)
await app.interactUrl("...", {
  prompt: "Complete OAuth flow",
});

// Later: Reuse authenticated session (read-only)
const result = await app.scrapeUrl("https://app.example.com/dashboard", {
  profile: "authenticated",
  profileReadOnly: true,
});
```

## Error Handling

```typescript
try {
  const result = await app.interactUrl(url, {
    prompt: "Click button",
    timeout: 30,
  });
} catch (error) {
  if (error.includes("timeout")) {
    console.log("Page took too long to respond");
  } else if (error.includes("not found")) {
    console.log("Element not found on page");
  } else {
    console.log("Interaction failed:", error);
  }
}
```

## Common Patterns

### Pagination Loop

```typescript
let scrapeId;
const allResults = [];

for (let page = 1; page <= 5; page++) {
  if (page === 1) {
    // Initial scrape
    const result = await app.scrapeUrl(url);
    scrapeId = result.id;
    allResults.push(...result.results);
  } else {
    // Click next
    const result = await app.interactUrl(url, {
      prompt: "Click next page button",
      scrapeId,
    });
    allResults.push(...result.results);
  }
}
```

### Filter + Extract

```typescript
await app.interactUrl(url, {
  prompt: "Click category dropdown",
});

await app.interactUrl(url, {
  prompt: "Select 'Electronics'",
});

const result = await app.interactUrl(url, {
  prompt: "Extract filtered results as JSON",
});
```

## See Also

- [firecrawl-extract](../../firecrawl-extract/SKILL.md) — CLI interact
- [scrape-pattern.md](scrape-pattern.md) — Simple page extraction
- [crawl-pattern.md](crawl-pattern.md) — Bulk extraction
