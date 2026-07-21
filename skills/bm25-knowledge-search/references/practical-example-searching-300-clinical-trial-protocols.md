# Practical Example: Searching 300 Clinical Trial Protocols

### Scenario

You have 300 clinical trial protocols stored in `protocols.db`. A patient has "Type 2 Diabetes" and "Hypertension". You need to find the 3 most relevant protocols.

### Step 1: Index the Protocols

```python
import sqlite3
import os

def build_protocol_index(db_path, protocol_files):
    """
    Build FTS5 index from a directory of protocol files.
    
    Args:
        db_path: Path to create/use SQLite database
        protocol_files: List of (filename, content) tuples
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create raw table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS protocols_raw (
            id INTEGER PRIMARY KEY,
            filename TEXT UNIQUE,
            title TEXT,
            content TEXT,
            indexed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create FTS5 virtual table
    cursor.execute('''
        CREATE VIRTUAL TABLE IF NOT EXISTS protocols_fts USING fts5(
            title,
            content,
            content = 'protocols_raw',
            content_rowid = 'id'
        )
    ''')
    
    # Insert protocols
    for filename, content in protocol_files:
        # Extract title (first line or filename)
        lines = content.split('\n')
        title = lines[0][:100] if lines else filename
        
        try:
            cursor.execute('''
                INSERT INTO protocols_raw (filename, title, content)
                VALUES (?, ?, ?)
            ''', (filename, title, content))
        except sqlite3.IntegrityError:
            # Already indexed, skip
            pass
    
    # Rebuild FTS5 index
    cursor.execute('INSERT INTO protocols_fts(protocols_fts) VALUES(\'rebuild\')')
    conn.commit()
    conn.close()

# Example usage
protocols = [
    ('protocol_001.txt', 'Diabetes Type 2 Management\n\nInclusion: HbA1c > 7%, age 18-75\nExclusion: renal dysfunction\n...'),
    ('protocol_002.txt', 'Hypertension Control Trial\n\nInclusion: SBP > 140\nExclusion: diabetic nephropathy\n...'),
    # ... 298 more
]

build_protocol_index('protocols.db', protocols)
```

### Step 2: Search with RRF

```python
def search_protocols(db_path, patient_conditions, limit=3):
    """
    Search protocols by patient conditions.
    Returns top-3 most relevant protocols.
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Build query: combine patient conditions with AND
    fts_query = ' AND '.join(patient_conditions)
    
    # Query 1: BM25 ranking
    cursor.execute('''
        SELECT id, title, bm25(protocols_fts) as score
        FROM protocols_fts
        WHERE protocols_fts MATCH ?
        ORDER BY score
        LIMIT 100
    ''', (fts_query,))
    
    bm25_results = cursor.fetchall()
    
    if not bm25_results:
        return []
    
    # Convert to RRF scores
    from collections import defaultdict
    k = 60
    rrf_scores = defaultdict(float)
    
    for rank, (doc_id, title, score) in enumerate(bm25_results):
        rrf_scores[doc_id] += 1 / (k + rank + 1)
    
    # Fetch full documents for top results
    results = []
    for doc_id, rrf_score in sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)[:limit]:
        cursor.execute('''
            SELECT id, filename, title, content
            FROM protocols_raw
            WHERE id = ?
        ''', (doc_id,))
        row = cursor.fetchone()
        if row:
            results.append({
                'id': row[0],
                'filename': row[1],
                'title': row[2],
                'content': row[3],
                'relevance_score': rrf_score
            })
    
    conn.close()
    return results

# Usage
patient_conditions = ['diabetes', 'hypertension']
relevant_protocols = search_protocols('protocols.db', patient_conditions, limit=3)

for protocol in relevant_protocols:
    print(f"Title: {protocol['title']}")
    print(f"Relevance: {protocol['relevance_score']:.4f}")
    print(f"Content preview: {protocol['content'][:200]}...")
    print('---')
```

---
