---
name: vision-helpers
description: >-
  GPT-4o-powered browser helpers that replicate the see-understand-click-verify
  loop, enabling agents to interact with any UI element using natural language
  instead of CSS selectors or hardcoded coordinates.
version: 1.0.0
author: ASA
trigger-phrases:
  - "vision helpers"
---

# Vision-Guided Browser Helpers

**Version:** 1.0.0
**Added:** 2026-05-06
**Location:** `~/Developer/browser-harness/agent-workspace/agent_helpers.py`
**Wrapper:** `~/.openclaw/workspace/tools/vision-bh`

---

## What this is

A set of GPT-4o-powered browser helpers that replicate the "see → understand → click → verify" loop that Manus uses natively. They work inside any `browser-harness` session and give agents the ability to interact with any UI element using natural language descriptions instead of CSS selectors or hardcoded coordinates.

**MECE boundaries:**

| Tool | Use when |
|---|---|
| `vision_click()` | You don't know the coordinates and need the LLM to find the target visually |
| `click_at_xy()` | You already know the coordinates (faster, no API call) |
| `vision_read()` | You need to extract text or check state without parsing the DOM |
| `vision_assert()` | You need a True/False check on page state (e.g., "is the form submitted?") |
| `vision_extract()` | You need structured data from a page without writing CSS selectors |
| Peekaboo | Native macOS app control (not browser) -- uses its own annotation system |

---

## Quick start

```bash
# Use the vision-bh wrapper (recommended) -- vision helpers are pre-loaded
~/.openclaw/workspace/tools/vision-bh -c "
goto_url('https://example.com')
wait_for_load()
vision_click('the Sign In button')
result = vision_read('Is the login form visible?')
print(result)
"
```

Or import manually in a regular browser-harness session:

```python
import sys, os
sys.path.insert(0, os.path.expanduser('~/Developer/browser-harness/agent-workspace'))
from agent_helpers import vision_click, vision_read, vision_find, vision_assert, vision_extract
```

---

## Helper reference

### `vision_click(description, model='gpt-4o-mini', verify=True)`

Screenshot → GPT-4o finds element → `click_at_xy` → optional verify screenshot.

```python
# Simple click
vision_click("the Login button")

# Click with high-accuracy model for dense UIs
vision_click("the third row in the pricing table", model="gpt-4o")

# Click without verify (faster)
vision_click("the Accept cookies button", verify=False)
```

Returns `(x, y)` coordinates that were clicked.

---

### `vision_find(description, img_path, model='gpt-4o-mini')`

Ask GPT-4o to find an element in a screenshot and return `(x, y)` coordinates.
Use when you want to take the screenshot yourself and reuse it for multiple lookups.

```python
img = capture_screenshot()
x, y = vision_find("the blue Submit button", img)
click_at_xy(x, y)

# Reuse the same screenshot for multiple lookups (saves API calls)
login_x, login_y = vision_find("the email input", img)
pass_x, pass_y = vision_find("the password input", img)
```

---

### `vision_read(question, model='gpt-4o-mini')`

Screenshot → GPT-4o answers a question about the current page.

```python
# Extract text
price = vision_read("What is the total price shown in the cart?")

# Check for errors
error = vision_read("Is there an error message visible? If so, what does it say?")

# Read structured content
stories = vision_read("List the first 5 story titles on this page")

# CAPTCHA detection
if "yes" in vision_read("Is there a CAPTCHA on this page?").lower():
    raise RuntimeError("CAPTCHA detected -- human intervention required")
```

---

### `vision_assert(condition, model='gpt-4o-mini')`

Screenshot → GPT-4o returns `True` or `False` for a yes/no condition.

```python
# Verify a step completed
vision_click("the Submit button")
wait_for_load()
if not vision_assert("Is a success confirmation message visible?"):
    raise RuntimeError("Form submission may have failed")

# Check login state
if not vision_assert("Is the user logged in?"):
    vision_click("the Sign In button")
```

---

### `vision_extract(fields, model='gpt-4o-mini')`

Screenshot → GPT-4o extracts multiple named fields as a dict.

```python
# Scrape structured data without CSS selectors
data = vision_extract(["company name", "job title", "salary", "location", "posted date"])
# Returns: {"company name": "Acme Corp", "job title": "Engineer", "salary": "$120k", ...}

# Extract lead info from a storm damage listing
lead = vision_extract([
    "property address",
    "damage type",
    "contact name",
    "phone number",
    "estimated damage value"
])
```

Returns a dict. Fields not visible on the page return `null`. If the LLM response is unparseable, returns `{"_raw": "<raw response>"}`.

---

## Model selection

| Model | Use for | Cost |
|---|---|---|
| `gpt-4o-mini` (default) | Most UI tasks -- buttons, forms, simple layouts | Low |
| `gpt-4o` | Dense UIs, tables, complex layouts, small text | Higher |

---

## Cost awareness

Each `vision_*` call makes one OpenAI API call with a screenshot (~100-300KB base64 encoded). At gpt-4o-mini rates this is approximately $0.001-0.003 per call. For high-frequency automation loops, prefer `click_at_xy()` with known coordinates and only use vision helpers when coordinates are unknown.

---

## Known gotchas

1. **API key must be in environment** -- The `vision-bh` wrapper sources `~/.zshrc` automatically. If calling from a LaunchAgent or cron job, ensure `OPENAI_API_KEY` is set in the plist `EnvironmentVariables`.

2. **Screenshot path** -- `capture_screenshot()` returns a temp path. Pass it directly to `vision_find()`. Do not save screenshots to the workspace directory -- use `/tmp/`.

3. **Retina displays** -- On Retina (2x) displays, the screenshot pixel coordinates are 2x the logical coordinates. `click_at_xy()` expects logical coordinates. The vision helpers handle this automatically by using `capture_screenshot()` which normalises for Retina.

4. **Dynamic content** -- Take a fresh screenshot immediately before calling `vision_find()` -- don't reuse screenshots from earlier in the session if the page may have changed.

5. **Coordinate drift** -- For forms with many fields, use `vision_find()` on a fresh screenshot for each field rather than reusing one screenshot for all fields.

---

## References

- `~/Developer/browser-harness/agent-workspace/agent_helpers.py` -- source
- `~/.openclaw/workspace/tools/vision-bh` -- wrapper script
- `skills/browser-harness/SKILL.md` -- full browser-harness reference
- `skills/peekaboo/SKILL.md` -- native macOS app automation (complementary)
- `skills/playwright/SKILL.md` -- headless DOM automation (complementary)
