# Four Core Compression Strategies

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
