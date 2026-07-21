# Interact: Browser Interaction & Multi-Step Workflows

Control a live browser session after scraping. Click buttons, fill forms, navigate, handle pagination, login flows.

## Command

```bash
firecrawl interact [options]
```

## Options

| Option | Description | Example |
|--------|-------------|---------|
| `--prompt <text>` | Natural language instruction | `--prompt "Click the login button"` |
| `--code <code>` | Code to execute (bash, python, node) | `--code "agent-browser click @e5"` |
| `--language <lang>` | Language for code: bash, python, node | `--language bash` |
| `--timeout <seconds>` | Execution timeout (default: 30, max: 300) | `--timeout 60` |
| `--scrape-id <id>` | Target a specific scrape (default: last) | `--scrape-id abc123` |
| `-o, --output <path>` | Output file path | `-o .firecrawl/interaction-result.json` |

## Workflow: Scrape First, Then Interact

```bash
# 1. Scrape the initial page
firecrawl scrape "https://app.example.com/search"

# 2. Interact with natural language
firecrawl interact --prompt "Click on the search box"
firecrawl interact --prompt "Type 'authentication' in the search box"
firecrawl interact --prompt "Press Enter to search"

# 3. Extract results
firecrawl interact --prompt "Extract all product names and prices as JSON"

# 4. Stop when done
firecrawl interact stop
```

## Profiles: Persist Browser State (Cookies, Auth)

Profiles save cookies, localStorage, and authentication state across scrapes.

### Authentication Flow

```bash
# Step 1: Scrape login page with profile
firecrawl scrape "https://app.example.com/login" --profile myapp

# Step 2: Interact to fill login form
firecrawl interact --prompt "Fill in email with user@example.com"
firecrawl interact --prompt "Fill in password with mypassword"
firecrawl interact --prompt "Click the login button"

# Step 3: Later, reuse authenticated profile (read-only)
firecrawl scrape "https://app.example.com/dashboard" \
  --profile myapp \
  --no-save-changes
```

### Persistent Sessions Across Time

```bash
# Session 1: Set up authenticated profile
firecrawl scrape "https://app.example.com/login" --profile banking
firecrawl interact --prompt "Authenticate with 2FA"

# Session 2 (next day): Reuse the profile
firecrawl scrape "https://app.example.com/account" --profile banking
# Still authenticated! No re-login needed.
```

## Common Patterns

### Handle Pagination

```bash
# Scrape first page
firecrawl scrape "https://example.com/products"

# Click through pages and collect results
firecrawl interact --prompt "Click next page"
firecrawl interact --prompt "Scroll down and get all product names"

# Continue for multiple pages
firecrawl interact --prompt "Click next page"
firecrawl interact --prompt "Get all product names"
```

### Fill and Submit Forms

```bash
# 1. Scrape the form page
firecrawl scrape "https://example.com/contact"

# 2. Fill form fields
firecrawl interact --prompt "Fill name field with 'John Doe'"
firecrawl interact --prompt "Fill email with 'john@example.com'"
firecrawl interact --prompt "Fill message with 'Hello'"

# 3. Submit
firecrawl interact --prompt "Click submit button"

# 4. Get confirmation
firecrawl interact --prompt "Extract the confirmation message"
```

### Handle Dropdown Menus

```bash
# 1. Scrape page with dropdown
firecrawl scrape "https://example.com/filters"

# 2. Interact with dropdown
firecrawl interact --prompt "Click the category dropdown"
firecrawl interact --prompt "Select 'Electronics' from the dropdown"

# 3. Get filtered results
firecrawl interact --prompt "Get all product titles from the results"
```

### Multi-Step Complex Flow

```bash
# 1. Login
firecrawl scrape "https://app.example.com/login" --profile myapp
firecrawl interact --prompt "Enter credentials and login"

# 2. Navigate
firecrawl interact --prompt "Click 'Reports' in the sidebar"

# 3. Filter
firecrawl interact --prompt "Select date range 'Last 30 Days'"
firecrawl interact --prompt "Click 'Apply Filters'"

# 4. Extract
firecrawl interact --prompt "Get all report data as JSON table"

# 5. Cleanup
firecrawl interact stop
```

### Wait for Content to Load

```bash
# Scrape page
firecrawl scrape "https://example.com/real-time"

# Wait for dynamic content
firecrawl interact --prompt "Wait 3 seconds for data to load" --timeout 5
firecrawl interact --prompt "Click 'Load More' and wait for results"
```

## Code-Based Interaction (Advanced)

For precise control, use code instead of natural language prompts.

### Bash Commands

```bash
firecrawl interact --code "agent-browser click @e5" --language bash
firecrawl interact --code "agent-browser type 'search query'" --language bash
```

### Python

```bash
firecrawl interact --code "
browser.find_element('id', 'search').click()
browser.find_element('id', 'search').send_keys('authentication')
" --language python
```

### Node.js

```bash
firecrawl interact --code "
await page.click('button[type=submit]');
await page.waitForNavigation();
" --language node
```

## Tips

- **Always scrape first:** `interact` requires a scrape ID from a previous `firecrawl scrape` call
- **Scrape ID is automatic:** You don't need `--scrape-id` for sequential commands (default: last scrape)
- **Use `firecrawl interact stop`** to free resources and close the session
- **Profiles persist across sessions:** Great for authenticated workflows
- **`--no-save-changes`** read-only mode: use profile without modifying it
- **Timeouts are important:** Set appropriate timeouts for slow pages or multi-step flows
- **Natural language is usually better:** `--prompt` is easier than writing code
- **Extract as JSON:** Ask for JSON output for structured results

## Output Examples

### Natural Language Prompt Output

```bash
firecrawl interact --prompt "Get all prices on this page as JSON"

# Returns: JSON array of prices
```

### Status of Interaction

```bash
# Returns: Status message confirming click/interaction succeeded
```

## Escalation

- **If interact is too complex:** Consider whether a full browser automation tool (Puppeteer, Playwright) is better
- **For web scraping only:** Try [scrape](scrape.md) first -- it's faster and cheaper
- **For structured data extraction:** Try [firecrawl-agent](../../firecrawl-agent/SKILL.md)

## See Also

- [scrape.md](scrape.md) — Single page extraction (try this first)
- [crawl.md](crawl.md) — Bulk extraction of many pages
- [firecrawl-agent](../../firecrawl-agent/SKILL.md) — AI-powered extraction
