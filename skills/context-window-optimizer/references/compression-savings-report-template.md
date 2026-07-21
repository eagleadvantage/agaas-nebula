# Compression Savings Report Template

After applying a compression strategy, record what you saved:

```markdown
### Compression Report: [Task Name]

**Original approach:**
- Tool: [web_fetch / read / exec grep]
- Input size: [50KB / 100MB / 10GB]
- Context cost: [5,000 tokens / 20,000 tokens]

**Compressed approach:**
- Strategy: [Intent-Driven Filtering / Subprocess Isolation / Chunking / Search Before Read]
- Output size: [2KB / 500 lines]
- Context cost: [300 tokens / 800 tokens]

**Savings:** [4,700 tokens / 19,200 tokens]
**Ratio:** [94% / 96%] reduction

**How it was done:**
[Brief explanation of the compression pattern used]

**Validation:**
- [ ] Original task completed with compressed output
- [ ] No data loss (results still valid)
- [ ] Compression logic is reusable for similar tasks
```

**Example:**

```markdown
### Compression Report: a-company contracting Customer Reviews

**Original approach:**
- Tool: exa__web_fetch_exa
- Input size: 35KB (full Google Business profile page)
- Context cost: ~7,000 tokens

**Compressed approach:**
- Strategy: Intent-Driven Filtering
- Output size: 5 lines (name, rating, count, top review)
- Context cost: ~300 tokens

**Savings:** 6,700 tokens (95.7% reduction)

**How it was done:**
Fetched with `extractMode: text` (not markdown), scanned specifically for "★" rating pattern and review count. Extracted: a-company contracting | 4.8 | 127 reviews | "Excellent work and fair pricing."

**Validation:**
- [x] Got the exact rating and review count needed
- [x] No data loss (have everything for lead scoring)
- [x] Pattern reusable for other contractor lookups
```

---
