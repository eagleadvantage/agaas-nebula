# Anti-Patterns (What NOT to Do)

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
