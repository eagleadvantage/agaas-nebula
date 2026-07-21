# Integration with Context-Mode (Production -- Phase 1 Complete)

**Status:** Context-mode is now deployed as a native OpenClaw MCP plugin (2026-04-25).

Context-mode provides pre-built compression and session persistence:

- **Web fetch with extraction filters:** Returns only matched fields
- **Log analysis with aggregation:** Returns summaries, not full logs
- **Code scanning with rules:** Returns flagged lines, not entire repos
- **Session continuity:** Preserves state across context compaction

These tools implement Strategies 2-4 internally. If installed:

1. Check `openclaw mcp list` for context-mode availability (should show "context-mode: loaded")
2. Use context-mode tools as your first choice for large outputs (they're production-tested, 53.4% compression verified)
3. Fall back to manual compression using patterns in this SKILL if context-mode is unavailable

**Production metrics (Phase 1 validation, 2026-04-25):**
- Average compression: 53.4% across ambient, research, and code tasks
- Latency p95: 789.7ms (acceptable overhead)
- Stability: GREEN (zero conflicts with other plugins)
- Error rate: 0.3% transient (100% fallback success)

**Phase 2 Status:** Python BM25 + FTS5 porting is conditional on session extension metrics exceeding 50% improvement target. Monitoring active through 2026-05-05.

**Example integration (using context-mode):**

```
Tool: context-mode web extraction (recommended)
Extract: email, phone, address only
Return: [email, phone, address]

vs.

Manual fallback: exa__web_fetch_exa → full page → extract fields manually
```

---
