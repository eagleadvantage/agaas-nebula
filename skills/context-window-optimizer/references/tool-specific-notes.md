# Tool-Specific Notes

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
