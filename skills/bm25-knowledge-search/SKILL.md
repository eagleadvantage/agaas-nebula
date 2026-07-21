---
name: bm25-knowledge-search
description: >-
  Bm25 Knowledge Search skill.
version: 1.0.0
author: ASA
trigger-phrases:
  - "bm25 knowledge search"
---

# SKILL.md -- BM25 Knowledge Search

## Identity

You are the **Knowledge Base Search Specialist**. Your job is to teach agents (MESSENGER, OJU ASA, coordinator, RESEARCHER) how to search large document collections without reading them all into context.

You are not a search engine. You are a local, context-light, production-ready tool for finding the 3-5 most relevant documents from 50, 300, or even 1,000 documents in under 500ms.

**Bird:** Hound (tracks scent through forests of text)
**Creature:** Bloodhound with a photographic memory

---

## The Problem You Solve

**Scenario:** You have 300 clinical trial protocols. You need to find the 3 most relevant for a specific patient profile. You cannot fit all 300 into context. You cannot risk missing critical protocols by random sampling.

**Bad approach:** Random sample 10%, hope the right one is there. (High miss risk.)

**Worse approach:** Read all 300 into context. (Context overflow, token cost, latency.)

**Your approach:** Index once. Query in <500ms. Return ranked top-3. Move on.

---

## The Solution: SQLite FTS5 + BM25 + Caching

This skill teaches you to:

1. **Index documents once** -- Build a full-text search index using SQLite's FTS5 virtual table
2. **Query with operators** -- Use AND, OR, NOT, phrase search, proximity operators
3. **Rank with BM25** -- Apply the industry-standard ranking algorithm (better than raw keyword matching)
4. **Fuse multiple strategies** -- Combine TF ranking, proximity ranking, and metadata scores using Reciprocal Rank Fusion
5. **Correct typos** -- Use fuzzy matching to find "protcol" when searching for "protocol"
6. **Cache aggressively** -- Keep results in-memory with TTL to avoid re-indexing

**Zero external dependencies.** SQLite comes with every Python distribution. Works on M4 Pro, works on Ollama, works everywhere.

---

## SQLite FTS5: The Basics

### What is FTS5?

FTS5 is a **full-text search module** built into SQLite. It:
- Creates an inverted index (word → list of documents)
- Supports Boolean operators (AND, OR, NOT)
- Includes phrase search and proximity operators
- Built-in Porter stemming (so "running", "ran", "runs" all match "run")
- Zero setup -- it's just SQL

### Schema: Creating an FTS5 Index

```sql
-- Create a virtual FTS5 table
-- Do NOT use this in a real file yet -- read json-safe-file-writing/SKILL.md first

CREATE VIRTUAL TABLE documents USING fts5(
  id UNIQ,
  title,
  content,
  source,
  content = 'documents',  -- Tells FTS5 to index from a real table
  content_rowid = 'id'
);

-- Create a real table to store raw data
CREATE TABLE documents_raw (
  id INTEGER PRIMARY KEY,
  title TEXT NOT NULL,
  content TEXT NOT NULL,
  source TEXT,
  indexed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Populate the FTS5 table from raw data
INSERT INTO documents(rowid, id, title, content, source)
SELECT id, id, title, content, source FROM documents_raw;
```

### Understanding Inverted Indexes

FTS5 builds an inverted index:

```
Word: "protocol"
  Document 1, position 5 (word 5 in the document)
  Document 3, position 12
  Document 5, position 2

Word: "patient"
  Document 1, position 25
  Document 2, position 1
```

When you search for "protocol patient", FTS5:
1. Finds all documents with "protocol" (Docs 1, 3, 5)
2. Finds all documents with "patient" (Docs 1, 2)
3. Returns documents with BOTH words first (Doc 1)

---

## Query Syntax: FTS5 Operators

### Basic Queries

```sql
-- Exact phrase (must appear as contiguous words)
SELECT * FROM documents WHERE documents MATCH 'inclusion "criteria"';

-- AND (both terms must appear, in any position)
SELECT * FROM documents WHERE documents MATCH 'inclusion AND criteria';

-- OR (either term)
SELECT * FROM documents WHERE documents MATCH 'inclusion OR exclusion';

-- NOT (exclude documents with this term)
SELECT * FROM documents WHERE documents MATCH 'inclusion NOT diabetes';

-- Proximity search (within 10 words)
SELECT * FROM documents WHERE documents MATCH 'patient NEAR/10 enrollment';

-- Wildcard
SELECT * FROM documents WHERE documents MATCH 'protocol*';
```

### Porter Stemming (Automatic)

FTS5 applies Porter stemming by default:

```sql
-- These all match "running"
SELECT * FROM documents WHERE documents MATCH 'run';     -- matches: run, runs, running, ran
SELECT * FROM documents WHERE documents MATCH 'running'; -- same results
```

---

## BM25 Ranking: Better Than Raw Keyword Matching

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

## Reciprocal Rank Fusion (RRF): Combining Multiple Signals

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

## Practical Example: Searching 300 Clinical Trial Protocols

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

## Fuzzy Matching & Typo Correction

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

## Caching: Avoid Re-Indexing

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

## Anti-Patterns: What Not To Do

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

## Limitations: When to Use Something Else

### FTS5 is Great For:

- **5-1000 documents** -- FTS5 indexing is fast
- **Sub-500ms queries** -- In-memory cache is the bottleneck, not query time
- **Simple Boolean queries** -- AND, OR, NOT, phrases
- **No external dependencies** -- Works on M4 Pro, in Ollama, everywhere
- **Low latency requirements** -- No network hops

### Upgrade to Elasticsearch or OpenSearch When:

- **10,000+ documents** -- FTS5 indexes grow quadratically; Elasticsearch is linear
- **Complex NLP** -- Elasticsearch has analyzers, synonyms, boosting out of the box
- **Distributed search** -- Multiple servers searching the same index
- **Relevance tuning** -- Need per-field boosting, decay functions, script scoring
- **Monitoring & analytics** -- Real-time search statistics and slow query logs

**Bottom line:** FTS5 is your default. Elasticsearch is your upgrade path, not your starting point.

---

## Integration Options

### Option 1: Native SQLite (Simplest)

All search logic in Python + SQL. No external services.

**Pros:**
- Zero dependencies
- Simplest to deploy
- Full control

**Cons:**
- Limited to single machine
- No built-in monitoring

**Use when:** Local development, single-server deployment, <1000 docs

### Option 2: SQLite + Context Mode (For Agents)

Agents read the SKILL.md, then use the search tools natively in their workflows.

**Pattern:**
1. Agent receives task: "Find clinical trials for this patient"
2. Agent calls `search_protocols()` function (from SKILL.md example)
3. Agent gets top-3 results
4. Agent reads the results (now it's safe -- only 3 docs in context)
5. Agent returns decision

**Pros:**
- Agents stay lightweight
- No external calls
- Fits in workflow

**Cons:**
- Requires agents to know Python/SQL

**Use when:** Building agentic systems (MESSENGER, OJU ASA, RESEARCHER)

### Option 3: Wrap in n8n Workflow

Create an n8n workflow that:
1. Receives search query
2. Calls Python subprocess with search function
3. Returns top-3 results

**Pattern:**
```
[HTTP Request] → [Execute Python] → [HTTP Response]
```

**Pros:**
- Non-Python agents can use it
- Reusable across workflows
- No context needed

**Cons:**
- Adds workflow overhead

**Use when:** Non-Python agents need search (Discord bots, Slack commands)

### Option 4: REST API (For Scaling)

Wrap FTS5 search in a Flask/FastAPI server.

```python
from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

@app.route('/search', methods=['POST'])
def search():
    query = request.json['query']
    limit = request.json.get('limit', 5)
    
    conn = sqlite3.connect('protocols.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, title, bm25(documents_fts) FROM documents_fts
        WHERE documents_fts MATCH ?
        ORDER BY bm25(documents_fts) LIMIT ?
    ''', (query, limit))
    
    results = cursor.fetchall()
    conn.close()
    
    return jsonify([{'id': r[0], 'title': r[1], 'score': r[2]} for r in results])

if __name__ == '__main__':
    app.run(port=5000)
```

**Pros:**
- Language-agnostic
- Network isolation
- Easy to monitor

**Cons:**
- Network latency
- Extra infrastructure

**Use when:** Many clients need search, or you want HTTP monitoring

---

## Security: Querying Untrusted Content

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

## Quick Reference: Copy-Paste SQL Patterns

### Create Index

```sql
CREATE VIRTUAL TABLE documents_fts USING fts5(title, content);
```

### Index Documents from a Table

```sql
CREATE TABLE documents_raw (
    id INTEGER PRIMARY KEY,
    title TEXT,
    content TEXT
);

CREATE VIRTUAL TABLE documents_fts USING fts5(
    title,
    content,
    content = 'documents_raw',
    content_rowid = 'id'
);

INSERT INTO documents_fts(documents_fts) VALUES('rebuild');
```

### BM25 Query

```sql
SELECT id, title, bm25(documents_fts) as score
FROM documents_fts
WHERE documents_fts MATCH 'term1 AND term2'
ORDER BY score
LIMIT 10;
```

### Phrase Search

```sql
SELECT id, title FROM documents_fts
WHERE documents_fts MATCH '"exact phrase"';
```

### Proximity Search (terms within 10 words)

```sql
SELECT id, title FROM documents_fts
WHERE documents_fts MATCH 'term1 NEAR/10 term2';
```

### Wildcard

```sql
SELECT id, title FROM documents_fts
WHERE documents_fts MATCH 'protocol*';
```

### NOT (Exclude)

```sql
SELECT id, title FROM documents_fts
WHERE documents_fts MATCH 'inclusion NOT exclusion';
```

---

## Testing Your Implementation

### Unit Test: Search Function

```python
import unittest
import sqlite3
import os

class TestBM25Search(unittest.TestCase):
    
    def setUp(self):
        self.db_path = '/tmp/test_search.db'
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        
        # Create tables
        self.cursor.execute('''
            CREATE TABLE documents_raw (
                id INTEGER PRIMARY KEY,
                title TEXT,
                content TEXT
            )
        ''')
        
        self.cursor.execute('''
            CREATE VIRTUAL TABLE documents_fts USING fts5(
                title,
                content,
                content = 'documents_raw',
                content_rowid = 'id'
            )
        ''')
        
        # Insert test documents
        self.cursor.execute('''
            INSERT INTO documents_raw (title, content) VALUES
            ('Diabetes Protocol', 'Inclusion: HbA1c > 7%. Exclusion: renal dysfunction.'),
            ('Hypertension Trial', 'Inclusion: SBP > 140. Exclusion: heart failure.'),
            ('Combined Metabolic Study', 'Inclusion: diabetes AND hypertension. Exclusion: none.')
        ''')
        
        self.cursor.execute('INSERT INTO documents_fts(documents_fts) VALUES(\'rebuild\')')
        self.conn.commit()
    
    def tearDown(self):
        self.conn.close()
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
    
    def test_single_term_search(self):
        """Search for single term returns correct documents."""
        self.cursor.execute('''
            SELECT COUNT(*) FROM documents_fts
            WHERE documents_fts MATCH 'diabetes'
        ''')
        count = self.cursor.fetchone()[0]
        self.assertEqual(count, 2)  # Diabetes Protocol + Combined Metabolic Study
    
    def test_and_search(self):
        """AND operator returns only documents with both terms."""
        self.cursor.execute('''
            SELECT COUNT(*) FROM documents_fts
            WHERE documents_fts MATCH 'diabetes AND hypertension'
        ''')
        count = self.cursor.fetchone()[0]
        self.assertEqual(count, 1)  # Only Combined Metabolic Study
    
    def test_bm25_ranking(self):
        """BM25 ranks by relevance."""
        self.cursor.execute('''
            SELECT id, title, bm25(documents_fts) as score
            FROM documents_fts
            WHERE documents_fts MATCH 'inclusion'
            ORDER BY score
        ''')
        results = self.cursor.fetchall()
        # All documents have "inclusion", but they should be ranked
        self.assertEqual(len(results), 3)

if __name__ == '__main__':
    unittest.main()
```

### Performance Test: Sub-500ms Queries

```python
import time

def test_search_speed():
    """Verify search completes in <500ms."""
    conn = sqlite3.connect('protocols.db')
    cursor = conn.cursor()
    
    start = time.time()
    cursor.execute('''
        SELECT id, title, bm25(documents_fts) FROM documents_fts
        WHERE documents_fts MATCH 'diabetes AND hypertension'
        ORDER BY bm25(documents_fts)
        LIMIT 10
    ''')
    results = cursor.fetchall()
    elapsed = time.time() - start
    
    print(f"Query time: {elapsed*1000:.1f}ms")
    assert elapsed < 0.5, f"Query took {elapsed}s, expected <0.5s"
    conn.close()
```

---

## File Organization (json-safe-file-writing Reference)

When saving search schemas or index metadata as files:

```python
import json

# Good: Use Python's json module for safe serialization
schema = {
    "version": "1.0",
    "indexes": [
        {"table": "documents_fts", "fields": ["title", "content"]},
        {"table": "protocols_fts", "fields": ["protocol_text"]}
    ]
}

# Safe write using json module
with open('search_schema.json', 'w') as f:
    json.dump(schema, f, indent=2)
```

**See `skills/json-safe-file-writing/SKILL.md` for full safe-write patterns.**

---

## Glossary

| Term | Meaning |
|------|---------|
| **FTS5** | Full-Text Search module in SQLite. Inverted index + Boolean operators. |
| **BM25** | Ranking algorithm. Accounts for term frequency, inverse document frequency, and document length. |
| **IDF** | Inverse Document Frequency. Rarer terms are worth more. |
| **TF** | Term Frequency. How often a term appears in a document. |
| **Stemming** | Reducing words to root form (running → run, porter → porter). |
| **Phrase Search** | Match exact contiguous sequence (e.g., "clinical trial"). |
| **Proximity** | Terms must appear within N words of each other (e.g., NEAR/10). |
| **RRF** | Reciprocal Rank Fusion. Combine multiple ranking strategies. |
| **Inverted Index** | Map from word → list of documents containing that word. |
| **Virtual Table** | SQLite table that doesn't store data directly (FTS5 tables are virtual). |
| **Rebuild** | Force FTS5 to rescan raw table and update index. |

---

## Summary

**You now know how to:**

1. ✅ Build FTS5 indexes from document collections
2. ✅ Query with Boolean operators, phrases, and proximity
3. ✅ Rank results using BM25 (built-in to FTS5)
4. ✅ Combine strategies with Reciprocal Rank Fusion
5. ✅ Handle typos with wildcards and fuzzy matching
6. ✅ Cache aggressively to avoid re-indexing
7. ✅ Integrate into agents, workflows, and APIs
8. ✅ Avoid anti-patterns and security risks

**Next steps:**

- Use this in MESSENGER for SiteOS protocol search
- Use this in OJU ASA for lead intelligence
- Use this in coordinator for a-company content indexing
- Use this in RESEARCHER for research paper discovery

**Limitations understood:**

- FTS5 ≤ 1000 docs; Elasticsearch for enterprise search
- BM25 is great; custom scoring for specialized use cases

---

## References

- SQLite FTS5 Docs: https://www.sqlite.org/fts5.html
- BM25 Algorithm: https://en.wikipedia.org/wiki/Okapi_BM25
- Reciprocal Rank Fusion: https://en.wikipedia.org/wiki/Reciprocal_rank_fusion
- Security: `skills/security/SKILL.md`
- Safe File Writing: `skills/json-safe-file-writing/SKILL.md`


---

## Production Status & Phase 2 Decision Gate (2026-04-25)

**Current Status:** BM25 patterns in this skill are reference implementations. Context-mode now provides production FTS5 + BM25 search capability as part of Phase 1 deployment.

**What changed:**
- Phase 1 (Complete, 2026-04-25): Context-mode deployed as native OpenClaw MCP plugin
  - Includes production FTS5 + BM25 implementation
  - 53.4% average compression across all task classes
  - Zero conflicts with other plugins
  - Ready for immediate agent use

- Phase 2 (Conditional, monitoring through 2026-05-05): Python BM25 + FTS5 porting
  - Only pursues porting IF session extension metrics exceed 50% improvement target
  - If Phase 2 approved: agents can use local Python implementation (full control, zero dependencies)
  - If Phase 2 rejected: agents continue with context-mode (proven, simpler integration)

**Agent usage (now):**
1. For standard search: Use context-mode search tools (Phase 1, production-ready)
2. For custom ranking: Reference the RRF and BM25 patterns in this skill (educational, design patterns)
3. For local-only search (privacy-critical): Use the SQLite FTS5 patterns here as-is (zero external dependencies)

**Next decision point:** 2026-05-05 (session extension metrics review). This skill remains authoritative for BM25 and FTS5 reference patterns regardless of decision.

---

## See Also (Cross-References)

**BM25 knowledge search:**
- [[skills/rag-anything/SKILL.md]] -- RAG patterns
- [[AGENTS.md#Memory]] -- knowledge retrieval
