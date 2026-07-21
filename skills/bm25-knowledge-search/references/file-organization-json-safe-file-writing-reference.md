# File Organization (json-safe-file-writing Reference)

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
