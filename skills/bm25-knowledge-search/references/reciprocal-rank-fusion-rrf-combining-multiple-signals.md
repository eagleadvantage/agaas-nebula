# Reciprocal Rank Fusion (RRF): Combining Multiple Signals

### The Problem

A single ranking strategy can miss relevant documents:
- **TF-based ranking** misses documents that mention the term once but are highly relevant
- **Proximity ranking** might rank a document highly just because two terms are close together
- **Metadata signals** (source, date, author) matter too

### The Solution: RRF

RRF combines multiple ranking strategies by converting each rank to a score, then averaging:

```
RRF_score(doc) = 1 / (k + rank_from_strategy_1) + 1 / (k + rank_from_strategy_2) + ...

Where k = 60 (standard constant)
```

### Copy-Paste-Ready RRF Example

```python
import sqlite3
from collections import defaultdict

def rrf_search(db_path, query, limit=5):
    """
    Search using RRF: combine BM25 + proximity + metadata signals
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Strategy 1: BM25 ranking
    cursor.execute('''
        SELECT id, title, rank FROM documents
        WHERE documents MATCH ?
        ORDER BY rank
        LIMIT 100
    ''', (query,))
    bm25_results = cursor.fetchall()
    
    # Strategy 2: Proximity ranking (terms must be close)
    # Count the number of document segments where query terms appear together
    cursor.execute('''
        SELECT id, title, COUNT(*) as proximity_score FROM documents
        WHERE documents MATCH ?
        GROUP BY id
        ORDER BY proximity_score DESC
        LIMIT 100
    ''', (f'"{query}"',))  # Force phrase search for proximity
    proximity_results = cursor.fetchall()
    
    # Combine using RRF
    k = 60
    rrf_scores = defaultdict(float)
    
    for rank, (doc_id, title, _) in enumerate(bm25_results):
        rrf_scores[doc_id] += 1 / (k + rank + 1)
    
    for rank, (doc_id, title, _) in enumerate(proximity_results):
        rrf_scores[doc_id] += 1 / (k + rank + 1)
    
    # Sort by combined RRF score
    final_results = sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)[:limit]
    
    # Fetch full document details
    results = []
    for doc_id, score in final_results:
        cursor.execute('SELECT id, title, content FROM documents_raw WHERE id = ?', (doc_id,))
        row = cursor.fetchone()
        if row:
            results.append({
                'id': row[0],
                'title': row[1],
                'content': row[2],
                'rrf_score': score
            })
    
    conn.close()
    return results
```

---
