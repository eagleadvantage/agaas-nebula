# SQLite FTS5: The Basics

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
