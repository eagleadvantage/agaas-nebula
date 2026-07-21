# Fuzzy Matching & Typo Correction

### Problem

User searches for "protcol" (typo) and gets no results.

### Solution: Fuzzy Edit Distance

SQLite does not have built-in fuzzy matching, but FTS5's wildcard can approximate it:

```sql
-- Wildcard search (matches "protocol", "protocols", "protocoled")
SELECT * FROM documents WHERE documents MATCH 'protoc*';
```

For more advanced fuzzy matching, use Python:

```python
from difflib import SequenceMatcher

def fuzzy_search(db_path, query, threshold=0.8):
    """
    Search with typo tolerance using fuzzy matching.
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get all unique terms in the index
    cursor.execute('''
        SELECT DISTINCT word FROM documents_vocab
    ''')
    
    vocab = [row[0] for row in cursor.fetchall()]
    
    # Find similar terms
    similar_terms = []
    for term in vocab:
        similarity = SequenceMatcher(None, query.lower(), term.lower()).ratio()
        if similarity > threshold:
            similar_terms.append(term)
    
    # Search using similar terms
    if similar_terms:
        or_query = ' OR '.join(similar_terms)
        cursor.execute('''
            SELECT id, title, bm25(documents) as score
            FROM documents
            WHERE documents MATCH ?
            ORDER BY score
            LIMIT 10
        ''', (or_query,))
        return cursor.fetchall()
    
    conn.close()
    return []
```

---
