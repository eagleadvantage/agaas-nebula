# Decision Tree: "Should I Compress This?"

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
