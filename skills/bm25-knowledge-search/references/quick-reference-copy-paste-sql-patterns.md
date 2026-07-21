# Quick Reference: Copy-Paste SQL Patterns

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
