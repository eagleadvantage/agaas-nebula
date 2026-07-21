---
name: context-window-optimizer
description: >-
  Optimize context windows by compacting, purging, or summarizing session
  history.
version: 1.0.0
author: ASA
trigger-phrases:
  - "optimize context window"
  - "compact session to save tokens"
  - "measure context usage"
  - "manage context limits"
  - "purge knowledge base"
---

# Context Window Optimizer
## What This Skill Owns Exclusively

- Core functionality as described above
- Related features in this domain



Master the art of compression: recognize when tool output bloats your context, filter ruthlessly for intent, and run expensive operations in isolation.

Most tool calls return far more than you need. This skill teaches you to identify what you're actually looking for, compress aggressively, and keep context pressure under control.

---

## When to Read This Skill

Before any task involving:

- Web fetches (pages often 50KB+; you need 5% of that)
- Log file analysis (logs are verbose; you want patterns)
- API responses (metadata, pagination, unrelated fields)
- Large file reads (config files, code repos, datasets)
- Recursive directory scans
- Any operation where context pressure is >70%

**Quick trigger:** If your last tool call returned >2KB and you're only using 10% of it, you should've compressed it first.

---

## The Core Problem (in 30 Seconds)

Agent sees a 50KB web page. Agent reads all 50KB into context. Agent extracts 5 facts. Agent burned 10,000 tokens on junk.

**Better:** Agent knows exactly what 5 facts it needs (intent). Agent filters or extracts. Agent reads 2KB. Agent keeps 9,500 tokens.

This skill teaches the "better" path.

---

## Four Core Compression Strategies

Pick the right strategy based on what you're doing.

### 1. Intent-Driven Filtering (Fastest)

**When:** You know exactly what you're looking for before fetching.

**How:**
1. State your intent: "I need email addresses and phone numbers from this page"
2. Use targeted tools: `web_fetch` with `extractMode: text` (smaller), not markdown
3. Scan the result (not read deeply) for your target
4. Extract only matches
5. Discard the rest

**Example:**

```
Intent: Find "a-company contracting" customer reviews and ratings

Fetch: https://maps.google.com/search?q=a-company+contracting
Extract mode: text (not markdown -- markdown adds formatting bulk)

Scan for pattern: "★★★★★" or "4.8 stars"
Extract: "a-company contracting | 4.8 stars | 127 reviews"

Result saved to context: 1 line instead of 25KB page
```

**When NOT to use:** When you don't know what you're looking for yet. (Use Strategy 2 instead.)

---

### 2. Subprocess Isolation (Most Powerful)

**When:** Output is large AND you have a specific extraction task.

**How:**
1. Write a small script (Python/bash) that does the extraction
2. Run it outside context (via `exec` with pipe-to-temp)
3. Return only results
4. Never load the intermediate file into context

**Example:**

```bash
# Goal: Find all HTTP 500 errors in a 100MB log file
# Bad: Read the whole file into context, then search

# Good: Run extraction outside context
exec --command: |
  grep "HTTP 500" /var/log/app.log | \
  awk '{print $1, $3}' | \
  sort | uniq -c | \
  sort -rn > /tmp/errors_summary.txt && \
  head -20 /tmp/errors_summary.txt
```

Result: Agent sees only top 20 errors, not 100MB of logs.

**Context cost:** 50 lines instead of 50,000 lines.

**Python example (extract form submissions from 5MB HTML file):**

```python
import re

with open('/tmp/large_page.html') as f:
    content = f.read()

# Extract form fields only
forms = re.findall(r'<form[^>]*>(.*?)</form>', content, re.DOTALL)
fields = []
for form in forms:
    inputs = re.findall(r'<input[^>]*name=["\']([^"\']+)', form)
    fields.extend(inputs)

# Return only the list
for field in sorted(set(fields)):
    print(field)
```

Save as `/tmp/extract_fields.py`, run via `exec python3 /tmp/extract_fields.py`.

Result: Agent sees field names only (20 lines), not 5MB HTML (50,000 lines).

**When to use:**
- File is >1MB
- Your task is extraction/filtering/counting (not full reading)
- You have a clear extraction rule

**Anti-pattern:** Running subprocess just to read the file, then loading the result back into context. (That's not compression; that's busy work.)

---

### 3. Chunking + Search (For Exploration)

**When:** You don't know what you're looking for yet, but the file is large.

**How:**
1. Read a small chunk (1-5KB)
2. Scan it for what you need
3. If found, stop
4. If not found, read the next chunk
5. Set a hard limit (max 5-10 chunks) to avoid unbounded context bloat

**Example (analyzing a 500KB clinical protocol):**

```
Goal: Find the patient exclusion criteria

Step 1: Read lines 1-50 (header section)
  Result: Doesn't mention exclusion criteria
  
Step 2: Read lines 100-200 (patient population section)
  Result: Found "Exclusion criteria:" heading
  
Step 3: Read lines 200-300 (exclusion list)
  Result: 25-line exclusion criteria found
  
Step 4: Stop reading. Use those 25 lines.

Context loaded: 75 lines (not 5,000+ lines)
```

**Tools to use:**
- `read` with `offset` and `limit` parameters (designed for chunking)
- `exec` with `head`, `tail`, `sed` for specific sections
- `grep` for pattern-based search (tells you which lines have what you want)

**When NOT to use:** If you already know what you're looking for (use Strategy 1 instead). If the file is <10KB (just read it).

---

### 4. Search Before Read (Prevention)

**When:** You want to know if something is in a file BEFORE reading it.

**How:**
1. Use `grep`, `rg` (ripgrep), or `find` to search for your target
2. If found, read only those lines
3. If not found, skip entirely

**Example (finding your company in a 10MB user list):**

```bash
# Bad: Load 10MB into context, search for "Acme"

# Good: Search first
exec --command: grep -n "Acme" /data/user_list.csv
```

Result tells you:
- Line 247: Acme Co
- Line 5102: Acme Holdings

Now read only those 2 lines (not 10MB).

**Tools:**
- `grep` (fast, simple)
- `rg` (faster, handles binary files)
- `filesystem__search_files` (built-in tool, searches across directory)

**Anti-pattern:** Reading entire large directories into context. Use `filesystem__search_files` with glob patterns instead.

---

## Decision Tree: "Should I Compress This?"

Use this checklist BEFORE calling any tool that returns output:

1. **Do I know exactly what I'm looking for?**
   - YES → Use **Intent-Driven Filtering** (Strategy 1)
   - NO → Continue to step 2

2. **Is the expected output >2KB?**
   - YES → Continue to step 3
   - NO → Skip compression, just read normally

3. **Is my extraction task simple** (count, grep, filter)?
   - YES → Use **Subprocess Isolation** (Strategy 2)
   - NO → Continue to step 4

4. **Can I narrow down the search first** (file exists? pattern can be found?)?
   - YES → Use **Search Before Read** (Strategy 4)
   - NO → Continue to step 5

5. **Is the file/page >100KB?**
   - YES → Use **Chunking + Search** (Strategy 3)
   - NO → Read normally (compression overhead not worth it)

**Quick mental map:**
```
Small (<10KB) + Know what I want? → Read normally
Large (>100KB) + Know what I want? → Intent-Driven Filtering (Strategy 1)
Huge (>1MB) + Complex extraction? → Subprocess Isolation (Strategy 2)
Don't know what I want + Large? → Chunking + Search (Strategy 3)
Not sure if it exists + Searchable? → Search Before Read (Strategy 4)
```

---

## Integration with Context-Mode (Production -- Phase 1 Complete)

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

## Anti-Patterns (What NOT to Do)

### Anti-Pattern 1: "Compress After Reading"

❌ Bad:
```
Fetch 50KB page → load into context → search for target → compress
```

✅ Good:
```
Decide what you want → fetch targeted content → load only match → done
```

Compression BEFORE reading is the point. Doing it after wastes tokens already spent.

---

### Anti-Pattern 2: "Subprocess Return Everything"

❌ Bad:
```bash
# Subprocess reads file, returns full file content
exec cat /tmp/huge_file.txt
```

✅ Good:
```bash
# Subprocess reads file, returns only what you need
exec grep "error" /tmp/huge_file.txt | wc -l
```

Running a subprocess just to read the file defeats the purpose. The subprocess should do the filtering.

---

### Anti-Pattern 3: "Chunking Without a Stop Limit"

❌ Bad:
```
Read chunk 1 → not found
Read chunk 2 → not found
Read chunk 3 → not found
... (continues indefinitely)
```

✅ Good:
```
Set limit: max 10 chunks before stopping
Read chunk 1, 2, 3... up to 10
If not found by chunk 10, conclude it doesn't exist
```

Open-ended chunking is unbounded context bloat. Always set a hard limit.

---

### Anti-Pattern 4: "Searching in Context"

❌ Bad:
```
Load entire 100MB log file into context
Search within it using model (uses context for search)
```

✅ Good:
```
Use grep/rg outside context to find what you need
Load only matches into context
```

The model is expensive at searching large text. Unix tools (grep, rg) are free.

---

### Anti-Pattern 5: "Compression for Tiny Files"

❌ Bad:
```
File is 1KB
Still applies compression strategy 2 (subprocess)
Overhead: 500 tokens for Python setup, 50 tokens saved from compression
Net loss
```

✅ Good:
```
File is 1KB
Just read it directly
No compression needed when the file is small
```

Know when compression's overhead exceeds the savings. For <10KB files, usually not worth it.

---

## Practical Examples by Domain

### contracting Leads (Eagle Advantage Context)

**Goal:** Extract qualified leads from a web directory (1000+ listings).

Without compression:
- Fetch page → 50KB
- Load all 50KB into context
- Manually parse for "roof replacement" + "the-city" matches
- Cost: 10,000 tokens in context

With compression:
```bash
exec curl https://directory.example.com/contracting | \
  grep -i "roof replacement" | \
  grep -i "the-city" | \
  awk -F'|' '{print $1, $2, $3}' | \
  head -50
```
- Cost: 50 lines in context (~800 tokens)
- Savings: 9,200 tokens

---

### Clinical Protocols (SiteOS Context)

**Goal:** Find all drug interaction warnings in a 500KB protocol PDF (text extracted).

Without compression:
- Extract PDF → 500KB text
- Load into context
- Search for "contraindicated" or "warning"
- Cost: 100,000+ tokens

With compression:
```bash
exec python3 << 'EOF'
with open('/tmp/protocol.txt') as f:
    lines = f.readlines()

warnings = [line for line in lines if 'contraindicated' in line.lower()]
for w in warnings[:50]:  # Limit to first 50
    print(w.strip())
EOF
```
- Cost: 50 lines in context (~800 tokens)
- Savings: 99,200+ tokens

---

### Design Portfolios (a-company Context)

**Goal:** Catalog all design project images from a portfolio website.

Without compression:
- Fetch portfolio page → 100KB HTML + metadata
- Parse manually in context for image URLs
- Cost: 20,000 tokens

With compression:
```bash
exec curl https://a-companyinteriors.com/portfolio | \
  grep -o '<img[^>]*src="[^"]*"' | \
  sed 's/.*src="\([^"]*\)".*/\1/' | \
  sort -u
```
- Cost: 30-50 lines (~500 tokens)
- Savings: 19,500 tokens

---

## Compression Savings Report Template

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

## Tool-Specific Notes

### web_fetch / exa__web_fetch_exa

**Compression lever:** `extractMode`
- `markdown` (default): formatted, includes structural markup (bulky)
- `text` (smaller): plain text, no formatting (use this for intent-driven filtering)

**Decision:**
- Need to understand page structure? → markdown
- Just looking for specific facts? → text

**Example:**

```python
# Bad: Markdown adds overhead
web_fetch(url="...", extractMode="markdown")  # 50KB

# Good: Text is leaner
web_fetch(url="...", extractMode="text")     # 15KB (compression built-in)
```

---

### read / filesystem__read_text_file

**Compression lever:** `offset` and `limit`
- Design for chunking
- Use when file is large and you can narrow down section

**Example:**

```python
# Read file in 100-line chunks
read(path="/tmp/huge_file.txt", offset=1, limit=100)   # Lines 1-100
read(path="/tmp/huge_file.txt", offset=101, limit=100) # Lines 101-200
```

---

### exec

**Most powerful compression lever:** Pipe + filter + capture

**Examples:**

```bash
# Count errors in a 100MB log (output: 1 line)
exec grep "ERROR" /var/log/app.log | wc -l

# Find largest files in a directory (output: 10 lines)
exec find /data -type f -exec ls -lh {} \; | sort -k5 -h | tail -10

# Extract unique email domains from a CSV (output: 50 lines)
exec cut -d',' -f2 /data/users.csv | awk -F'@' '{print $2}' | sort -u | head -50
```

Each of these would be 1,000+ lines if you loaded the raw data.

---

## Workflow Integration

Add this to your task analysis before making tool calls:

**Pre-Tool Checklist:**
- [ ] Do I know what I'm looking for? (Define intent)
- [ ] Will the output be large? (Estimate size)
- [ ] Is compression strategy applicable? (Check decision tree)
- [ ] Which strategy fits best? (Pick from 4 options)
- [ ] Have I set limits/bounds? (Prevent unbounded bloat)

**After Tool Call:**
- [ ] Did I get what I needed with minimal context cost?
- [ ] Could this be compressed further next time?
- [ ] Should I record this compression pattern for reuse?

---

## When Compression Fails

If you try compression and it doesn't work:

1. **Subprocess errors:** Fall back to reading the file normally (compression overhead > benefit)
2. **Filtering misses:** Your pattern was wrong. Read a chunk manually to recalibrate
3. **Chunking loop runs too long:** Stop after limit, conclude answer not in file
4. **Intent unclear:** Do one normal read to figure out what you actually need, then compress next time

Compression is a tool, not a rule. If it adds more overhead than it saves, abandon it and read normally.

---

## Summary

**Compress early, compress often, compress intentionally.**

1. **Know what you want before fetching** (Intent-Driven Filtering)
2. **Run extraction outside context** (Subprocess Isolation)
3. **Search before reading** (Search Before Read)
4. **Chunk large files** (Chunking + Search)
5. **Know when NOT to compress** (Tiny files, simple reads)

Master these four strategies and you'll keep context pressure low across every task.

---

## Quick Reference Card

| Situation | Strategy | Tool | Result |
|-----------|----------|------|--------|
| Know exactly what I want, large page | Intent-Driven Filtering | web_fetch + text mode | 5% of original |
| Need to count/filter from huge file | Subprocess Isolation | exec + grep/awk | <1% of original |
| Don't know what I want, huge file | Chunking + Search | read with offset/limit | One chunk at a time |
| Want to search before reading | Search Before Read | grep/rg or filesystem__search_files | Yes/no + location |
| Small file, simple read | No compression | read directly | Normal read |


---

## Phase 1 Completion Status (2026-04-25)

Context-mode Phase 1 deployment is complete with production validation. This skill's integration section has been updated to reflect current status. See `docs/context-mode-integration-guide.md` for Phase 1 completion details, Phase 2 decision gate, and troubleshooting.

**Key metrics:**
- Average compression verified: 53.4% across all task types
- Latency p95: 789.7ms (acceptable)
- Stability: 99.7% success rate
- Error recovery: 100% fallback success

**Phase 2 monitoring active through 2026-05-05.** Decision based on session extension metrics >50% improvement target.


## Known Gotchas

- None documented yet


---

## See Also (Cross-References)

**Context window management:**
- [[AGENTS.md#Context threshold (80% is the trigger)]] -- context pressure monitoring
- [[AGENTS.md#Subagent Protocol#Closing the Loop]] -- context-aware task routing
