---
name: playwright
description: >-
  Use DOM-based Playwright automation for fast, structured web interaction.
  Trigger on form filling, s
version: 1.0.0
author: ASA
trigger-phrases:
  - "automate browser interactions with DOM selectors"
  - "use Playwright for form filling and navigation"
  - "selector-based browser testing and scraping"
  - "fast, reliable web automation with Playwright"
  - "browser automation when page structure is known"
---

## What This Skill Owns Exclusively

- dom-based-browser-automation
# Playwright

Playwright is the structured web automation path. It works with the DOM, selectors, and scripted browser actions.

## Use this skill when
- the page structure is known or discoverable
- you need reliable form filling or navigation by selector
- you want fast extraction from structured pages
- a headless browser workflow is preferable to visual clicking

## Core workflow
1. Navigate to the target page.
2. Wait for the expected state or selector.
3. Interact using selectors or structured actions.
4. Verify the result with page content, state checks, or screenshots.
5. Fall back to Peekaboo when the DOM path is unclear.

## References
- `references/advanced-patterns.md`

## Known Gotchas

- Playwright waits for navigation by default -- may timeout on long-running operations
- Mobile emulation reduces performance significantly
- Headless mode may not work for certain JavaScript features
- Requires Python 3.8+ and dependencies installed

---

## See Also (Cross-References)

**Browser automation and web interaction:**
- [[skills/security/SKILL.md]] -- security for web interaction
- [[AGENTS.md#External Content Processing (SECURITY MANDATORY)]] -- untrusted content handling
