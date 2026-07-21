---
name: pageindex-rag
description: >-
  Reasoning-based RAG without vectors. Upload a document (PDF, DOCX, HTML) and
  ask complex multi-hop questions that vector search fails on. PageIndex uses LLM
  reasoning chains over document structure instead of embedding similarity.
  Use when rag-anything returns wrong chunks, when questions require cross-section
  synthesis, or when documents have tables/forms that embeddings mishandle.
  Requires PAGEINDEX_API_KEY (free tier available at pageindex.ai).
version: 1.0.0
author: ASA
trigger-phrases:
  - "ask questions about this document"
  - "reasoning-based RAG"
  - "vectorless retrieval"
  - "multi-hop document question"
  - "PageIndex"
  - "document Q&A without embeddings"
  - "cross-section document synthesis"
---
# PageIndex RAG

Vectorless, reasoning-based RAG. Where `rag-anything` uses embedding similarity,
PageIndex uses LLM reasoning chains over document structure. Handles tables,
forms, and cross-section synthesis that embeddings mishandle.

**When to use this vs `rag-anything`:**
- Use `rag-anything` for large corpora, fast keyword-style retrieval, or when you
  have no API key budget.
- Use `pageindex-rag` when the question requires synthesizing across multiple
  sections, involves tables/forms, or when `rag-anything` returns wrong chunks.

## Setup

```bash
export PAGEINDEX_API_KEY=your_key_here
# Get a free key at: https://pageindex.ai
```

## Core Tool

```bash
python3 skills/pageindex-rag/scripts/query.py <command> [options]
```

### Upload a document
```bash
python3 skills/pageindex-rag/scripts/query.py upload \
  --file contract.pdf \
  --save-id doc_id.txt    # saves the doc_id for later use
```

### Ask a question
```bash
python3 skills/pageindex-rag/scripts/query.py ask \
  --doc-id $(cat doc_id.txt) \
  --query "What are the payment terms and late fee structure?" \
  --output answer.json
```

### Multi-turn chat
```bash
python3 skills/pageindex-rag/scripts/query.py chat \
  --doc-id $(cat doc_id.txt)
# Opens interactive chat session
```

### Check retrieval status
```bash
python3 skills/pageindex-rag/scripts/query.py status --doc-id <id>
```

### List all documents
```bash
python3 skills/pageindex-rag/scripts/query.py list
```

## Extended Thinking

For complex multi-hop questions, enable extended thinking:
```bash
python3 skills/pageindex-rag/scripts/query.py ask \
  --doc-id <id> \
  --query "Compare the liability clauses in sections 4, 7, and 12" \
  --thinking          # enables extended reasoning chain
  --output answer.json
```

## Output Format

```json
{
  "answer": "The payment terms require net-30...",
  "citations": [
    {"page": 3, "section": "Section 4.2", "text": "..."}
  ],
  "thinking": "First I located section 4.2..."
}
```

## Workspace Use Cases

| Use Case | Command |
|---|---|
| Eagle Advantage: analyze permit docs | `upload` permit PDF → `ask` about scope |
| Contract review | `upload` contract → `ask` about clauses |
| Research synthesis | `upload` report → `chat` for exploration |
| Insurance claim docs | `upload` policy → `ask` about coverage |

## Testing

```bash
python3 skills/pageindex-rag/scripts/test_query.py
# Expected: 10/10 tests pass (no API key required for structural tests)
```
