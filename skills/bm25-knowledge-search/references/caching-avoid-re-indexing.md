# Caching: Avoid Re-Indexing

### Problem

Rebuilding the FTS5 index on every query is expensive (especially for 1000+ documents).

### Solution: In-Memory Cache with TTL

```python
import sqlite3
import time
from datetime import datetime, timedelta

class CachedSearchIndex:
    def __init__(self, db_path, ttl_seconds=3600):
        self.db_path = db_path
        self.ttl = ttl_seconds
        self._cache = {}  # query -> (timestamp, results)
        self._index_mtime = None
        self._conn = None
    
    def _is_cache_fresh(self, query):
        """Check if cached results are still valid."""
        if query not in self._cache:
            return False
        timestamp, results = self._cache[query]
        age = time.time() - timestamp
        return age < self.ttl
    
    def _is_index_stale(self):
        """Check if source database has been modified."""
        try:
            current_mtime = os.path.getmtime(self.db_path)
            if self._index_mtime is None:
                self._index_mtime = current_mtime
                return False
            if current_mtime > self._index_mtime:
                self._index_mtime = current_mtime
                return True
        except OSError:
            pass
        return False
    
    def search(self, query, limit=5):
        """
        Search with caching.
        Returns (results, source: 'cache' | 'disk')
        """
        # Check if results are cached and fresh
        if self._is_cache_fresh(query) and not self._is_index_stale():
            _, results = self._cache[query]
            return results, 'cache'
        
        # Execute query and cache
        if self._conn is None:
            self._conn = sqlite3.connect(self.db_path)
        
        cursor = self._conn.cursor()
        cursor.execute('''
            SELECT id, title, bm25(documents) as score
            FROM documents
            WHERE documents MATCH ?
            ORDER BY score
            LIMIT ?
        ''', (query, limit))
        
        results = cursor.fetchall()
        self._cache[query] = (time.time(), results)
        
        return results, 'disk'

# Usage
index = CachedSearchIndex('protocols.db', ttl_seconds=3600)

results, source = index.search('diabetes inclusion', limit=3)
print(f"Results from {source}")  # 'cache' or 'disk'
```

---
