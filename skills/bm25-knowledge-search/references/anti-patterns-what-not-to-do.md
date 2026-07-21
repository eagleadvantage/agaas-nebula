# Anti-Patterns: What Not To Do

### 1. Over-Indexing (Creating Too Many FTS5 Tables)

**Bad:**
```sql
CREATE VIRTUAL TABLE docs_fts1 USING fts5(content);
CREATE VIRTUAL TABLE docs_fts2 USING fts5(content);
CREATE VIRTUAL TABLE docs_fts3 USING fts5(content);
```

**Why:** Multiple indexes consume memory and create maintenance overhead.

**Good:**
```sql
CREATE VIRTUAL TABLE documents_fts USING fts5(content);
-- Single index for all queries
```

### 2. Stale Caches

**Bad:**
```python
cache = {}
def search(query):
    if query in cache:
        return cache[query]  # May be 1 hour old
    # ... search ...
```

**Why:** If documents change, users get wrong results.

**Good:**
Use TTL and invalidate on document updates (see Caching section above).

### 3. Poor BM25 Parameters

**Bad:**
```python
# Custom BM25 with wrong parameters
def bm25_score(tf, idf, doc_length, avg_length):
    k1 = 0.1  # Too low, term frequency barely matters
    b = 1.0   # 100% length normalization, biases short docs
    return idf * (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * doc_length / avg_length))
```

**Why:** Wrong parameters break ranking. Stick with FTS5's built-in BM25 (k1=1.5, b=0.75).

**Good:**
```sql
SELECT id, title, bm25(documents) FROM documents WHERE documents MATCH ?;
```

### 4. Reading All Documents Into Context

**Bad:**
```python
cursor.execute('SELECT content FROM documents')
all_docs = cursor.fetchall()
# Now all 300 docs are in memory and context
```

**Why:** Wastes tokens, risks context overflow, kills latency.

**Good:**
```python
cursor.execute('SELECT id, title FROM documents WHERE documents MATCH ? LIMIT 5', (query,))
# Just get IDs and titles, fetch content only if needed
```

### 5. Forgetting to Rebuild FTS5 After Insert

**Bad:**
```python
cursor.execute('INSERT INTO documents_raw VALUES (...)')
cursor.execute('SELECT * FROM documents_fts WHERE documents MATCH ?')
# Query returns 0 results because FTS5 index is stale
```

**Why:** FTS5 does not auto-sync with the raw table. You must explicitly rebuild.

**Good:**
```python
cursor.execute('INSERT INTO documents_raw VALUES (...)')
cursor.execute('INSERT INTO documents_fts(documents_fts) VALUES(\'rebuild\')')
cursor.execute('SELECT * FROM documents_fts WHERE documents MATCH ?')
```

---
