---
name: exa
description: >-
  Search the web using Exa.ai for deep semantic understanding and quality
  results.
version: 1.0.0
author: Unknown
trigger-phrases:
  - "search web with Exa"
  - "semantic web search"
  - "find research papers"
  - "discover content by meaning"
  - "advanced web search"
---

# Exa
## What This Skill Owns Exclusively

- Core functionality as described above
- Related features in this domain



Use Exa when the task needs stronger search, better developer-documentation retrieval, or clean crawled page content.

## Use this skill when
- the user wants current web research or source discovery
- you need code examples, API docs, SDK usage, or implementation patterns
- you already know the URL and want clean page content
- you need a small set of high-quality pages instead of a noisy search result dump

## Tool map
- `exa__web_search_exa` for general web search and source discovery
- `exa__get_code_context_exa` for code examples and API documentation
- `exa__crawling_exa` for full-page extraction or reading selected URLs
- `web_search` and `web_fetch` as fallback or lightweight companions

## Default workflow
1. Clarify whether the task is general research, code research, or known-URL reading.
2. Start with the narrowest Exa tool that matches the job.
3. If highlights are insufficient, crawl the best URL or small URL set.
4. Summarize findings with citations or URLs.
5. Flag stale docs when Exa results conflict with official source material.

## References
- `references/integration-examples.md`
- `references/troubleshooting.md`


## Known Gotchas

- None documented yet


---

## See Also (Cross-References)

**Web search and content security:**
- [[skills/security/SKILL.md]] -- external content security requirements
- [[AGENTS.md#External Content Processing (SECURITY MANDATORY)]] -- security checklist
