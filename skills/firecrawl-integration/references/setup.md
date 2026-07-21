# Setup: Credentials and SDK Installation

Get your API key and install the SDK for your language.

## Step 1: Get Your API Key

1. Go to [firecrawl.dev](https://firecrawl.dev)
2. Sign up or log in
3. Navigate to API Keys or Settings
4. Copy your API key (looks like `fc-xxxxxxxxxxxxxxxxxxxxxxxx`)

## Step 2: Create .env File

In your project root:

```bash
# .env
FIRECRAWL_API_KEY=fc-your-api-key-here

# Optional: For self-hosted Firecrawl
# FIRECRAWL_API_URL=https://your-instance.example.com
```

**Important:** Add `.env` to `.gitignore` to prevent accidentally committing secrets.

```bash
echo ".env" >> .gitignore
```

## Step 3: Install SDK for Your Language

### Node.js / TypeScript

```bash
npm install @firecrawl/sdk
# or
yarn add @firecrawl/sdk
# or
pnpm add @firecrawl/sdk
```

**Usage:**

```typescript
import FirecrawlApp from "@firecrawl/sdk";

const app = new FirecrawlApp({
  apiKey: <REDACTED-SECRET-ROTATE>,
});

const result = await app.scrapeUrl("https://example.com");
console.log(result.markdown);
```

### Python

```bash
pip install firecrawl-py
```

**Usage:**

```python
from firecrawl import FirecrawlApp

app = FirecrawlApp(api_key=os.getenv("FIRECRAWL_API_KEY"))

result = app.scrape_url("https://example.com")
print(result["markdown"])
```

### Rust

```bash
cargo add firecrawl-rs
```

**Usage:**

```rust
use firecrawl_rs::FirecrawlApp;

#[tokio::main]
async fn main() {
    let app = FirecrawlApp::new(
        std::env::var("FIRECRAWL_API_KEY").unwrap()
    );
    
    let result = app.scrape_url("https://example.com").await;
    println!("{:?}", result.markdown);
}
```

### Java

```xml
<!-- pom.xml -->
<dependency>
    <groupId>dev.firecrawl</groupId>
    <artifactId>firecrawl-java</artifactId>
    <version>1.0.0</version>
</dependency>
```

**Usage:**

```java
import dev.firecrawl.FirecrawlApp;

public class Main {
    public static void main(String[] args) {
        FirecrawlApp app = new FirecrawlApp(
            System.getenv("FIRECRAWL_API_KEY")
        );
        
        ScrapeResult result = app.scrapeUrl("https://example.com");
        System.out.println(result.getMarkdown());
    }
}
```

### Elixir

```bash
# mix.exs
{:firecrawl, "~> 1.0"}
```

**Usage:**

```elixir
app = Firecrawl.new(api_key: System.get_env("FIRECRAWL_API_KEY"))
{:ok, result} = Firecrawl.scrape_url(app, "https://example.com")
IO.puts(result["markdown"])
```

### cURL / REST

No SDK needed -- use HTTP directly.

**Basic request:**

```bash
curl -X POST https://api.firecrawl.dev/v1/scrape \
  -H "Authorization: Bearer $FIRECRAWL_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

**With `.env`:**

```bash
export FIRECRAWL_API_KEY="fc-your-key"
curl -X POST https://api.firecrawl.dev/v1/scrape \
  -H "Authorization: Bearer $FIRECRAWL_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

## Step 4: Verify Setup

### Node.js Test

```typescript
import FirecrawlApp from "@firecrawl/sdk";

const app = new FirecrawlApp();
const result = await app.scrapeUrl("https://example.com");
console.log("✓ Setup successful!");
console.log(result.markdown.substring(0, 200));
```

### Python Test

```python
import os
from firecrawl import FirecrawlApp

app = FirecrawlApp(api_key=os.getenv("FIRECRAWL_API_KEY"))
result = app.scrape_url("https://example.com")
print("✓ Setup successful!")
print(result["markdown"][:200])
```

### cURL Test

```bash
curl -X POST https://api.firecrawl.dev/v1/scrape \
  -H "Authorization: Bearer $FIRECRAWL_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}' \
  | jq '.markdown | .[0:200]'
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `Invalid API key` | Check `.env`, ensure key starts with `fc-` |
| `Unauthorized (401)` | Verify API key is correct and active |
| `Rate limit (429)` | Wait before retrying, upgrade plan if needed |
| `Module not found` | Run `npm install` (Node) or `pip install` (Python) |
| `FIRECRAWL_API_URL not recognized` | Set it in environment before initializing SDK |

## Self-Hosted Setup

If you're running Firecrawl on your own server:

```bash
# .env
FIRECRAWL_API_KEY=your-internal-key
FIRECRAWL_API_URL=https://your-firecrawl-instance.example.com
```

Then initialize the SDK with the custom URL:

**Node.js:**

```typescript
const app = new FirecrawlApp({
  apiKey: <REDACTED-SECRET-ROTATE>,
  apiUrl: process.env.FIRECRAWL_API_URL,
});
```

**Python:**

```python
app = FirecrawlApp(
    api_key=os.getenv("FIRECRAWL_API_KEY"),
    api_url=os.getenv("FIRECRAWL_API_URL")
)
```

## Next Steps

1. **Test basic scraping:** Run a verification script
2. **Choose an integration pattern:** See `references/patterns/`
3. **Read source-of-truth docs:** For detailed API reference
4. **Implement your feature:** Follow pattern examples in `references/examples/`
