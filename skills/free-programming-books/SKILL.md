---
name: free-programming-books
description: >-
  Reference index of 388k+ free programming books, courses, cheat sheets,
  interactive tutorials, and podcasts across all languages and technologies. Use
  when any agent or the owner needs to find learning resources, reference materials,
  or documentation for any programming language, framework, or technology.
  Triggers on phrases like "free resources for learning", "find a book on",
  "programming tutorials for", "free course on", "cheat sheet for", or "where can
  I learn". Primary users: WATCHER (capability evolution research), RESEARCHER
  (technology research), any agent onboarding to a new technology.
version: 1.0.0
author: ASA
trigger-phrases:
  - "free resources for learning"
  - "find a book on"
  - "programming tutorials for"
  - "free course on"
  - "cheat sheet for"
  - "where can I learn"
  - "free programming books"
---

# free-programming-books

The world's largest curated index of free programming learning resources. 388k+ stars. Covers every language, framework, and technology domain. Community-maintained under CC BY 4.0.

## How to Use

**Search interface (fastest):**
https://ebookfoundation.github.io/free-programming-books-search/

**Browse by language/topic (GitHub):**
https://github.com/EbookFoundation/free-programming-books/blob/main/books/free-programming-books-en.md

## Resource Categories

| Category | URL |
|---|---|
| Books (English) | [free-programming-books-en.md](https://github.com/EbookFoundation/free-programming-books/blob/main/books/free-programming-books-en.md) |
| Interactive tutorials | [free-programming-interactive-tutorials-en.md](https://github.com/EbookFoundation/free-programming-books/blob/main/more/free-programming-interactive-tutorials-en.md) |
| Online courses | [free-courses-en.md](https://github.com/EbookFoundation/free-programming-books/blob/main/courses/free-courses-en.md) |
| Cheat sheets | [free-programming-cheatsheets.md](https://github.com/EbookFoundation/free-programming-books/blob/main/more/free-programming-cheatsheets.md) |
| Podcasts | [free-podcasts-screencasts-en.md](https://github.com/EbookFoundation/free-programming-books/blob/main/casts/free-podcasts-screencasts-en.md) |

## Agent-Specific Use Cases

### WATCHER (Capability Evolution)
When evaluating a new tool or framework, search this index for free learning resources before spending time on paid courses. Use the search interface to find books, tutorials, and cheat sheets.

### AUTOPILOT (Autonomous Task Execution)
When an EPIC requires working with an unfamiliar technology, search this index to find reference material before starting. Store relevant links in the workspace knowledge base.

### Any Agent Onboarding to New Tech
Search the index first. If a free resource exists, use it. Only escalate to paid resources if the free ones are insufficient.

## Workflow

1. Go to https://ebookfoundation.github.io/free-programming-books-search/
2. Search for the technology (e.g., "LangGraph", "n8n", "FastAPI")
3. Select the most relevant resource (prefer books > interactive tutorials > courses)
4. Store the URL in the workspace wiki under `wiki/resources/`
5. Reference it in the relevant skill's `## See Also` section

## Blast Radius

**Upstream:** None — pure reference index, no installation required.

**Downstream:** Links point to external resources. Availability depends on external maintainers. Always verify a link works before sharing with the owner.

## Known Gotchas

- Links are community-curated — some may be stale. Verify before using.
- Content is in many languages — filter by English if needed.
- No API — web scraping or manual browsing only.

## See Also

- [[skills/local-deep-research/SKILL.md]] — for deeper research beyond books/courses
- [[skills/watcher/SKILL.md]] — capability evolution (primary consumer)
- [[wiki/resources/]] — workspace resource library where found links should be stored

## Verified Install (2026-05-07)
- **Repo**: `~/tools/free-programming-books`
- **Content**: 48 language directories, 388k+ resources
