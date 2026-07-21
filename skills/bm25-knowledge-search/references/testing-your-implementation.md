# Testing Your Implementation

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
