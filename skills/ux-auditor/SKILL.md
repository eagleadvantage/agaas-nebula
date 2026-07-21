---
name: ux-auditor
description: >-
  Run a production UI/UX, CRO, and SEO audit against the live Acme
  contracting websites using headless Playwright. Checks page load time, Core Web
  Vitals, critical element presence, console errors, broken images, missing alt
  text, meta descriptions, OG tags, H1 uniqueness, lead form fields, and mobile
  viewport rendering. Also runs an LLM-powered visual analysis on screenshots.
  Use during weekly audits, after marketing site deploys, or when conversion
  regressions are suspected.
version: 1.0.0
author: ASA
trigger-phrases:
  - "run ux audit on production"
  - "check the marketing site for cro issues"
  - "playwright audit"
  - "check page load time on production"
  - "audit the marketing site visually"
  - "check for broken images on production"
  - "check meta descriptions and og tags"
  - "mobile viewport check"
  - "lead form field audit"
  - "visual regression check"
  - "seo audit on production"
  - "check core web vitals"
  - "ux auditor"
  - "production ux check"
---

# UX Auditor

This skill runs a deterministic, tool-grounded UI/UX, CRO, and SEO audit against
the live production URLs for Acme Co. It uses headless Playwright
(Chromium) to visit each page and performs 12 automated checks, then optionally
runs an LLM-powered visual analysis on screenshots using GPT-4.1-mini.

**Production URLs audited:**
- `https://www.acmecontracting.com` (Marketing Site — Homepage)
- `https://www.acmecontracting.com/services` (Marketing Site — Services)
- `https://eagle-advantage-virid.vercel.app` (Eagle Advantage App — Login)

## What This Skill Owns Exclusively

- **Page Load Time:** Blocker if >5s, warning if >3s.
- **HTTP Status:** Blocker if any page returns 4xx or 5xx.
- **Console Errors:** Warning for any JavaScript console errors.
- **Meta Description:** Warning if missing or outside 50–160 chars.
- **Open Graph Tags:** Info if `og:title` or `og:image` are missing.
- **H1 Presence & Uniqueness:** Warning if missing; info if multiple.
- **Broken Images:** Warning for each broken image (up to 5).
- **Missing Alt Text:** Warning for images without alt attributes.
- **Critical Element Presence:** Warning if CTAs, lead forms, or nav are missing.
- **Mobile Viewport Rendering:** Warning if horizontal overflow at 375px.
- **Screenshot Capture:** Full-page screenshots saved to `/tmp/ux-audit-screenshots/`.
- **LLM Visual Analysis:** GPT-4.1-mini reviews each screenshot for CRO and UX issues.

## When NOT to Use This Skill

- Do not use for API contract validation (use `contract-auditor`).
- Do not use for security vulnerability scanning (use `security` or `shannon-pentester`).
- Do not use for logic or code review (use `code-diff-review` or `socratic-reasoner`).
- Do not use against staging/preview URLs without updating `PAGES` in the tool config.

## The Tool

This skill is enforced by one CLI tool. **Never rely on manual browser inspection alone.** Always run the tool for a reproducible, structured audit.

### `tools/playwright-ux-auditor.py`

Visits each production URL with headless Chromium, runs all 12 checks, takes
screenshots, and optionally calls GPT-4.1-mini for visual CRO analysis.

**Requirements:**
```bash
pip3 install playwright openai
python3 -m playwright install chromium
```

**Usage:**
```bash
# Run the full UX audit (outputs JSON to stdout)
python3 tools/playwright-ux-auditor.py

# With OpenAI visual analysis enabled
OPENAI_API_KEY=sk-... python3 tools/playwright-ux-auditor.py

# Pipe into jq for readable output
python3 tools/playwright-ux-auditor.py | jq '.ux_issues[] | select(.severity == "blocker")'

# Check summary only
python3 tools/playwright-ux-auditor.py | jq '.summary'
```

**Output schema:**
```json
{
  "ux_issues": [
    {
      "severity": "blocker|warning|info",
      "type": "ux",
      "location": "Marketing Site — Homepage",
      "issue": "...",
      "recommendation": "...",
      "url": "https://www.acmecontracting.com",
      "screenshot": "/tmp/ux-audit-screenshots/Marketing_Site_-_Homepage.png"
    }
  ],
  "screenshots_taken": 3,
  "pages_audited": 3,
  "blocker_count": 0,
  "warning_count": 4,
  "info_count": 2,
  "summary": "UX audit complete. 3 pages audited, 3 screenshots taken. 0 blockers, 4 warnings, 2 info."
}
```

## Integration with the 4-Pillar Weekly Audit

This skill is **Pillar 4** of the `Acme: Weekly Repo Auditor (4-Pillar)` n8n workflow (`NHYJFhjnIEkOlfLh`). It runs automatically every Sunday at 9:00 AM CT via an SSH `executeCommand` node on the Mac mini, with `OPENAI_API_KEY` injected from `.openclaw/workspace/.env` at runtime.

The `Parse UX Findings` node in the workflow reads the JSON output and merges it into the unified weekly audit report at `reports/audits/YYYY-MM-DD-weekly-audit.md`.

## Known Issues & Limitations

- The `networkidle` wait strategy may time out on pages with long-polling or WebSocket connections. The tool has a 15s timeout per page.
- LLM visual analysis requires `OPENAI_API_KEY` to be set. If missing, the check is skipped and logged as an `info` item.
- Screenshots are saved to `/tmp/ux-audit-screenshots/` on the Mac mini and are not persisted to the repo. They are ephemeral per run.
- The `critical_elements` selectors are heuristic. If the marketing site redesigns its CTA structure, the selectors in `PAGES` config must be updated.

## See Also

- [[skills/contract-auditor/SKILL|contract-auditor]] — Pillar 3 of the weekly audit
- [[skills/socratic-reasoner/SKILL|socratic-reasoner]] — Pillar 1 of the weekly audit
- [[skills/security/SKILL|security]] — Pillar 2 of the weekly audit
- [[skills/playwright/SKILL|playwright]] — General Playwright browser automation skill
- `tools/playwright-ux-auditor.py` — The underlying executable tool
- `n8n-workflows/weekly-repo-auditor-NHYJFhjnIEkOlfLh.json` — The n8n workflow
