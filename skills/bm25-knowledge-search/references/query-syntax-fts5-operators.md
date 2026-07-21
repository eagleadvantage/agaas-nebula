# Query Syntax: FTS5 Operators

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
