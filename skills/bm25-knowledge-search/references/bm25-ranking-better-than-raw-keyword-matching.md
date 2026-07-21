# BM25 Ranking: Better Than Raw Keyword Matching

### Why BM25?

**Raw keyword matching:** Count the number of matching terms. Problem: common words (the, a, and) inflate scores.

**BM25 (Best Matching 25):** Industry standard. Accounts for:
- **Term frequency (TF):** How often the term appears in the document
- **Inverse document frequency (IDF):** How rare the term is across all documents (rare terms are worth more)
- **Document length normalization:** Avoid bias toward long documents

### BM25 Formula (Accessible Version)

```
score(doc, query) = sum of [
  IDF(term) * (TF(term, doc) * (k1 + 1)) / (TF(term, doc) + k1 * (1 - b + b * doc_length / avg_doc_length))
]

Where:
  IDF(term) = log((N - df(term) + 0.5) / (df(term) + 0.5))
  N = total documents
  df(term) = documents containing the term
  k1 = 1.5 (controls term frequency saturation)
  b = 0.75 (controls length normalization)
```

**In plain English:**
1. Rare terms are worth more
2. A term appearing 5 times is better than 1 time, but 5 times is not 5x better (saturation)
3. A long document with "protocol" once is not ranked higher than a short document with "protocol" once

### SQLite FTS5 Built-in BM25

SQLite FTS5 includes a built-in BM25 ranking function:

```sql
-- Query with BM25 ranking
SELECT
  id,
  title,
  rank  -- negative value, closer to 0 is better
FROM documents
WHERE documents MATCH 'inclusion criteria'
ORDER BY rank;

-- Or use the bm25() function explicitly
SELECT
  id,
  title,
  bm25(documents) AS score
FROM documents
WHERE documents MATCH 'inclusion criteria'
ORDER BY bm25(documents);
```

**Note:** Lower (more negative) rank values = better matches. `-5.2` is better than `-2.1`.

---
