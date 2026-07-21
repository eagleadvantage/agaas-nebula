# Integration Options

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
