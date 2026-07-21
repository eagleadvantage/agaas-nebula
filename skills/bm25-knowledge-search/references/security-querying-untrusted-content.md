# Security: Querying Untrusted Content

### Risk: Query Injection

A user supplies a query like:

```
portfolio'; DROP TABLE documents; --
```

FTS5 operators are not SQL injection vectors (FTS5 uses a different parser), but defensive coding is still required.

### Safe Querying Pattern

Follow `skills/security/SKILL.md` before querying user-supplied data:

```python
import re

def sanitize_fts_query(user_input):
    """
    Remove dangerous characters from FTS query.
    FTS5 has its own syntax (MATCH, NEAR, etc.) that we don't allow from users.
    """
    # Allow only alphanumeric, spaces, and basic operators
    # No quotes, parentheses, or special FTS syntax
    safe_chars = re.sub(r'[^a-zA-Z0-9\s\-]', '', user_input)
    
    # Limit query length
    if len(safe_chars) > 200:
        raise ValueError("Query too long")
    
    return safe_chars.strip()

# Usage
def search_protocols(user_query, limit=5):
    try:
        safe_query = sanitize_fts_query(user_query)
        if not safe_query:
            return []
        
        conn = sqlite3.connect('protocols.db')
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, title, bm25(documents_fts) FROM documents_fts
            WHERE documents_fts MATCH ?
            ORDER BY bm25(documents_fts) LIMIT ?
        ''', (safe_query, limit))
        
        results = cursor.fetchall()
        conn.close()
        return results
    except Exception as e:
        # Log error, return empty results (fail safe)
        print(f"Search error: {e}")
        return []
```

---
