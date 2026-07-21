---
name: quarkdown
description: >-
  Turing-complete Markdown typesetting that generates HTML, PDF, reveal.js
  slides, and paged.js books from a single source. Use when any agent needs to
  produce polished documents, presentations, books, or knowledge bases from
  Markdown. Triggers on phrases like "generate a presentation", "create a PDF
  report", "build a slide deck", "typeset this document", "create a book from", or
  "generate slides". Primary users: SCRIBE (documentation generation), coordinator
  (a-company design proposals and lookbooks), MESSENGER (SiteOS protocol documents),
  ORCHESTRATOR (EPIC reports), WATCHER (capability evolution documentation).
version: 1.0.0
author: ASA
trigger-phrases:
  - "generate a presentation"
  - "create a PDF report"
  - "build a slide deck"
  - "typeset this document"
  - "create a book from"
  - "generate slides"
  - "quarkdown"
  - "polished document"
---

# Quarkdown

Turing-complete Markdown typesetting. Write once in `.qd` (Quarkdown Markdown), output to HTML, PDF, reveal.js slides, or paged.js books. Variables, functions, loops, and conditionals in Markdown.

## Installation

```bash
# macOS (Homebrew)
brew install quarkdown-labs/quarkdown/quarkdown

# Linux (curl installer)
curl -fsSL https://raw.githubusercontent.com/quarkdown-labs/get-quarkdown/refs/heads/main/install.sh | sudo env "PATH=$PATH" bash

# Verify
quarkdown --version
```

Requires Java 17+. For PDF: `npm install -g puppeteer`.

## Basic Usage

```bash
# Compile to HTML (default)
quarkdown c document.qd

# Compile to PDF
quarkdown c document.qd --pdf

# Live preview with hot reload
quarkdown repl

# Compile to slides (reveal.js)
quarkdown c presentation.qd --target slides

# Compile to paged book (paged.js)
quarkdown c book.qd --target book
```

## Quarkdown Syntax (key extensions over Markdown)

```markdown
# Variables
.var name {the owner}
Hello, .name!

# Functions
.function greet {
  name: String
  ---
  Hello, .name!
}
.greet {World}

# Loops
.foreach {1..5} {
  n: Number
  ---
  Item .n
}

# Conditionals
.if { .someVar == true } {
  This shows when true.
}

# Include other files
.include {chapter1.qd}

# Output target detection
.iftarget {html} {
  <div class="web-only">Web content</div>
}
```

## Output Targets

| Target | Command flag | Best for |
|---|---|---|
| HTML (plain) | `--target html` | Web pages, knowledge bases |
| HTML (paged) | `--target paged` | Print-ready documents |
| PDF | `--pdf` | Reports, proposals |
| Slides | `--target slides` | Presentations (reveal.js) |
| Book | `--target book` | Long-form documents (paged.js) |

## Agent-Specific Use Cases

### SCRIBE (Documentation)
Use Quarkdown for all workspace documentation that needs to be both web-readable and PDF-exportable. Write once, output both.

### coordinator (a company)
Use `--target paged` for client design proposals and lookbooks. Use `--target slides` for client presentations.

### MESSENGER (SiteOS / a-company Research)
Use `--pdf` for protocol documents and sponsor reports. Use `--target slides` for conference presentations.

### ORCHESTRATOR (EPIC Reports)
Use `generate_report` output from `local-deep-research` as input to Quarkdown for polished EPIC completion reports.

### WATCHER (Capability Evolution)
Use Quarkdown to generate capability evolution reports and skill documentation in both HTML and PDF.

## Workspace Templates

Store reusable templates in `skills/quarkdown/templates/`:
- `report.qd` — standard ASA report template
- `proposal.qd` — client proposal template (a-company/SiteOS)
- `slides.qd` — presentation template with ASA branding
- `epic-report.qd` — EPIC completion report template

## Blast Radius

**Upstream:** Java 17+, Node.js/npm/Puppeteer (PDF only). No API keys.

**Downstream:** Output files (HTML, PDF, slides). No persistent state. Safe to run in isolation.

**Cost:** Free — local computation only.

## Meta-Tool Review

1. For simple reports: use Markdown + `manus-md-to-pdf` (already installed). Use Quarkdown only when you need variables, functions, or multi-format output.
2. PDF requires Puppeteer — install once, then it's fast.
3. Use `quarkdown repl` for live preview during document development.
4. Store all templates in `skills/quarkdown/templates/` — don't recreate from scratch each time.

## Known Gotchas

- Requires Java 17+ — verify with `java -version` before running.
- PDF export requires Node.js + npm + Puppeteer (separate install).
- `.qd` files are not standard Markdown — syntax extensions are Quarkdown-specific.

## See Also

- `manus-md-to-pdf` CLI utility — simpler PDF generation for standard Markdown
- [[skills/quarkdown/templates/]] — workspace document templates
- [[skills/local-deep-research/SKILL.md]] — for generating research content to typeset

## Verified Install (2026-05-07)
 `~/tools/quarkdown-dist/quarkdown/bin/quarkdown`
- **Java**: OpenJDK 25.0.2 (via `brew install openjdk`)
- **PATH**: `~/bin` and `/opt/homebrew/opt/openjdk/bin` added to `~/.zshrc`
