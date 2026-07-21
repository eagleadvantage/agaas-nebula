## CSS Selectors (How to Target Elements)

**By ID:**
```css
#login-button
```

**By class:**
```css
.submit-btn
button.primary
.form-group input
```

**By attribute:**
```css
input[type="email"]
input[name="username"]
a[href*="example.com"]
button[data-action="save"]
```

**By text (Playwright-specific):**
```css
text=Login
text=/Sign.*In/i
```

**Combinators:**
```css
form#login input[name="email"]
div.container > button.submit
```

**Pro tips:**
- Use browser DevTools to find selectors: `Cmd+Opt+I` → Element Inspector
- More specific selectors are more reliable
- Avoid selectors with random IDs (they change on reload)
- Prefer `data-*` attributes if available

---

## Common Patterns for ASA

### Pattern 1: Basic Navigation + Click

```bash
# Navigate to a page
playwright__browser_navigate({"url": "https://api.example.com/dashboard"})

# Click a button by selector
playwright__browser_click({"selector": "button.submit"})

# Verify by taking screenshot (if needed)
playwright__browser_take_screenshot()
```

### Pattern 2: Login Flow

```bash
# Navigate to login
playwright__browser_navigate({"url": "https://app.example.com/login"})

# Fill email
playwright__browser_type({"selector": "input[name='email']", "text": "user@example.com"})

# Fill password
playwright__browser_type({"selector": "input[name='password']", "text": "secure_password"})

# Submit form
playwright__browser_click({"selector": "button[type='submit']"})

# Wait a moment for redirect
# (In real flows: check page content or wait for specific element)
```

### Pattern 3: Fill Complex Form

```bash
# Use fill_form for multiple fields at once
playwright__browser_fill_form({
  "selector": "form#contact-form",
  "fields": {
    "name": "the owner",
    "email": "mido@example.com",
    "company": "Acme",
    "message": "Let's automate contracting leads"
  }
})

# Submit
playwright__browser_click({"selector": "button[type='submit']"})
```

### Pattern 4: Extract Data from Page

```bash
# Get page snapshot (HTML + accessibility tree)
playwright__browser_snapshot()
# Returns: {html: "...", accessibility_tree: "..."}

# Or run custom JavaScript to extract data
playwright__browser_evaluate({
  "script": "document.querySelectorAll('.item').map(el => ({title: el.textContent, url: el.href}))"
})
```

### Pattern 5: Pagination Loop

```bash
# Navigate to list page
playwright__browser_navigate({"url": "https://api.example.com/items?page=1"})

# Loop: extract, click next, repeat
# Pseudo-code (you'd wrap this in a loop):
playwright__browser_evaluate({
  "script": "document.querySelectorAll('.item-title').map(el => el.textContent)"
})

# Check if next button exists
playwright__browser_evaluate({
  "script": "!!document.querySelector('a.next-page')"
})

# Click next
playwright__browser_click({"selector": "a.next-page"})

# Repeat
```

### Pattern 6: Handling Dynamic Content

```bash
# Navigate to page with dynamic content
playwright__browser_navigate({"url": "https://spa.example.com/dashboard"})

# Wait for API call to finish by checking for element
# (Playwright waits for element up to 30s by default)
playwright__browser_click({"selector": "button.load-data"})

# Then interact (playwright waits for element to appear)
playwright__browser_click({"selector": ".results .item:first-child"})
```

### Pattern 7: Error Recovery (with Peekaboo Fallback)

```bash
# Try to click with playwright
try:
  playwright__browser_click({"selector": "button.submit"})
except:
  # Fallback: take screenshot with peekaboo and analyze
  peekaboo_see({"annotate": True, "path": "/tmp/debug.png"})
  # → Now look at the screenshot, find the element ID, and click it
  peekaboo_click({"on": "B3"})  # Or whatever the ID is
```

---

## Advanced Patterns

### Pattern: Form Fill + Validation

```bash
# Fill form
playwright__browser_fill_form({
  "selector": "form#checkout",
  "fields": {
    "card_number": "4111111111111111",
    "expiry": "12/25",
    "cvv": "123"
  }
})

# Click submit
playwright__browser_click({"selector": "button.pay"})

# Get page snapshot to check for error/success message
snapshot = playwright__browser_snapshot()

# Check if success (look for success message in HTML)
if "Payment successful" in snapshot.html:
  # → success, proceed
else:
  # → error, handle accordingly
  error_msg = # extract from snapshot.html
  # → report error
```

### Pattern: API-like Interaction (SPA Navigation)

```bash
# Navigate to app
playwright__browser_navigate({"url": "https://app.example.com"})

# Trigger action that makes API call
playwright__browser_click({"selector": "button[data-action='refresh-data']"})

# Extract data from rendered page
data = playwright__browser_evaluate({
  "script": """
    JSON.stringify({
      leads: Array.from(document.querySelectorAll('.lead')).map(el => ({
        name: el.querySelector('.name')?.textContent,
        email: el.querySelector('.email')?.textContent,
        status: el.querySelector('[data-status]')?.dataset.status
      }))
    })
  """
})
```

### Pattern: Screenshot-Driven Debugging

```bash
# Something went wrong. Take a screenshot to see what's on screen.
playwright__browser_take_screenshot()
# → Shows visible page (even though playwright is headless)

# Then use peekaboo to interact:
# 1. peekaboo_see({"annotate": True, "path": "/tmp/see.png"})
# 2. Look at annotation IDs
# 3. peekaboo_click({"on": "B3"})

# Or if you can identify the selector from the screenshot:
playwright__browser_click({"selector": "newly-discovered-selector"})
```

---

## Integration with Peekaboo

When playwright doesn't work (unknown selectors, complex layout, visual verification), switch to peekaboo:

```bash
# Attempt 1: Use playwright (you know the selector)
try:
  playwright__browser_click({"selector": "#submit-btn"})
except ElementNotFound:
  # Fallback: Use peekaboo to see the page and click visually
  peekaboo_see({"annotate": True, "path": "/tmp/page.png"})
  # → Look at the annotation, find the button
  peekaboo_click({"on": "B2"})

# Or use both together:
# 1. peekaboo screenshot to understand layout
# 2. playwright to interact with known elements
# 3. peekaboo screenshot to verify result
```

**See `skills/peekaboo/SKILL.md` for visual automation and hybrid workflows.**

---

## Troubleshooting

### "Element not found" Error

**Cause:** Selector is wrong or element doesn't exist yet.

**Fix:**
1. Verify selector in browser DevTools: `Cmd+Opt+I` → Console → `document.querySelector('your-selector')`
2. Wait for element: is page still loading? Give it time.
3. Switch to peekaboo to see what's on screen:
   ```bash
   peekaboo_see({"annotate": True, "path": "/tmp/debug.png"})
   ```
4. Adjust selector based on what you see

### "Navigation timeout" Error

**Cause:** Page taking too long to load or URL is unreachable.

**Fix:**
1. Check URL is correct and accessible
2. Check network (is there a proxy? firewall?)
3. Try navigating from browser manually first to verify it works
4. Increase timeout (if supported by tool)

### "Selector too broad" Error

**Cause:** Multiple elements match the selector.

**Fix:**
1. Make selector more specific: add class, attribute, parent
2. Use `:first-child`, `:nth-child()` if multiple matches
3. Combine selectors: `form#login input[type="password"]`

### "Form submission didn't work"

**Cause:** Form validation error or unexpected page behavior.

**Fix:**
1. Check form fields are filled correctly: screenshot to verify
2. Look for validation error messages (playwright_snapshot())
3. Check for required fields you missed
4. Verify button is actually a submit button: `button[type="submit"]`

### Page is blank or shows error

**Fix:**
1. Take screenshot: `playwright__browser_take_screenshot()`
2. Check HTML with snapshot: `playwright__browser_snapshot()`
3. Look for error messages in HTML
4. Consider switching to peekaboo for visual debugging
5. Check if page requires JavaScript/dynamic loading (use peekaboo)

---

## State Management (ASA Best Practice)

When running long workflows, track state:

```python
state = {
  "current_page": "https://app.example.com/leads",
  "authenticated": True,
  "last_action": "clicked filter button",
  "results_count": 0
}

# Before each action, check state
if not state["authenticated"]:
  # Login first
  playwright__browser_navigate({"url": login_url})
  # ... login flow ...
  state["authenticated"] = True

# After each action, update state
try:
  playwright__browser_click({"selector": selector})
  state["last_action"] = f"clicked {selector}"
  snapshot = playwright__browser_snapshot()
  state["results_count"] = len(# extract results from snapshot)
except:
  state["last_error"] = str(exception)
  # Take screenshot for debugging
  playwright__browser_take_screenshot()
```

---

## When to Use Peekaboo Instead

Switch to peekaboo when:
1. You don't know the CSS selectors
2. You need to verify the visual outcome
3. Page has complex dynamic layout
4. You're debugging (need to see what's happening)
5. Interaction requires visual judgment

**Philosophy:** Playwright is for "I know exactly what to click and why." Peekaboo is for "I need to see and decide."

See `skills/peekaboo/SKILL.md` for visual workflows and hybrid automation.

---

## Examples: Real ASA Workflows

### Example 1: Eagle Advantage Lead Export

```bash
# Login to EA
playwright__browser_navigate({"url": "https://app.theeagleadvantage.com/login"})
playwright__browser_type({"selector": "input[name='email']", "text": ea_user})
playwright__browser_type({"selector": "input[name='password']", "text": ea_pass})
playwright__browser_click({"selector": "button[type='submit']"})

# Navigate to leads export
playwright__browser_navigate({"url": "https://app.theeagleadvantage.com/leads/export"})

# Select date range (if filters exist)
playwright__browser_click({"selector": "input[name='start_date']"})
playwright__browser_type({"selector": "input[name='start_date']", "text": "2026-04-01"})

# Export
playwright__browser_click({"selector": "button.export"})

# Wait for download / extract data
# (In real workflow: handle file download or API response)
```

### Example 2: Form Submission with Validation

```bash
# Navigate to contact form
playwright__browser_navigate({"url": "https://www.acmecontracting.com/contact"})

# Fill form
playwright__browser_fill_form({
  "selector": "form#contact",
  "fields": {
    "name": "John Homeowner",
    "email": "john@example.com",
    "phone": "713-555-1234",
    "type": "roof-replacement",
    "message": "Interested in roof replacement quote"
  }
})

# Submit
playwright__browser_click({"selector": "button[type='submit']"})

# Check for success message or error
snapshot = playwright__browser_snapshot()
if "Thank you" in snapshot.html:
  # → Success
else if "error" in snapshot.html:
  # → Extract error, report
  error = # regex or DOM parse
  # → Log error for investigation
```

---

## Tips for Reliability

1. **Use specific selectors:** Prefer `[data-testid]` or `[data-action]` over dynamic IDs
2. **Add waits:** Playwright waits by default, but be explicit about what you're waiting for
3. **Check results:** Always verify action succeeded (snapshot, evaluate, screenshot)
4. **Handle errors:** Catch exceptions and fall back to peekaboo/manual
5. **Log everything:** Track what you've done for debugging and audit
6. **Use state management:** Don't assume page state, check it
7. **Screenshot on failure:** Always take a screenshot when something goes wrong

---

## References

- Playwright docs: https://playwright.dev
- CSS selectors: https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_Selectors
- MCP spec: https://github.com/anthropics/model-context-protocol
- See also: `skills/peekaboo/SKILL.md` for visual automation

---
Part of: [[skills/playwright/SKILL.md]]
