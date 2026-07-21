---
name: rag-anything
description: >-
  Index and query multimodal documents (PDFs, DOCX, PPTX, XLSX, images) using a
  local knowledge graph
version: 1.0.0
author: ASA
trigger-phrases:
  - "index PDF or Word documents into a queryable knowledge graph"
  - "multimodal document processing with tables, images, and text"
  - "semantic search across multiple documents"
  - "index documents with vision model processing"
  - "build a local knowledge graph from PDFs and Office files"
---

## What This Skill Owns Exclusively

- document-indexing
- multimodal-rag
# RAG-Anything

Multimodal retrieval-augmented generation on top of LightRAG. Parses PDFs, Office documents, and images into a knowledge graph + vector store, then answers questions that span text, tables, images, and equations inside a single cohesive system.

This skill is the canonical home for: **local multimodal document intelligence (indexing + querying) via knowledge graph + vector hybrid retrieval.**

Source: https://github.com/HKUDS/RAG-Anything (MIT licensed, free for commercial use, no caveats).
Local clone: `~/.openclaw/workspace/references/rag-anything/` (read-only reference).

---

## When to use this skill vs. alternatives

| Need | Use |
|---|---|
| Ingest + classify ONE email attachment from Joel | `agents/messenger/bin/email_attachment_handler.py` + `document_classifier.py` |
| Extract plain text from a PDF for a single Haiku classification | `pdfplumber` / `python-docx` (already in the pipeline) |
| Scrape + extract from a **web page** | `skills/firecrawl-extract/` or `skills/firecrawl-scrape/` |
| Search the web | `skills/exa/` |
| **Index a document into a persistent knowledge graph** so you can answer questions later | **this skill** |
| **Query across multiple documents** with text + images + tables + equations | **this skill** |
| Do VLM-enhanced retrieval where images inside the doc need to be understood by a vision model | **this skill** |

**PHI hard gate (MESSENGER and any agent touching clinical data):** Before any document is indexed by this skill, run the pre-index checklist at `references/phi-gate-checklist.md`. Indexing is append-only on disk -- PHI caught after indexing cannot be cleanly removed without destroying and rebuilding the corpus. The rule is *catch PHI before `process_document_complete()`, not after*. When in doubt, do not index.

**MECE boundary:** The existing MESSENGER document pipeline is the *intake + triage* layer (download, classify, route). This skill is the *intelligence + query* layer (index, retrieve, answer). They are complementary. A typical flow:

```
email in -> email_attachment_handler.py -> document_classifier.py
     (intake)                          (triage, routes by category)
                                              |
                                              v
                          if category warrants deep retrieval:
                          this skill (rag-anything)
                          -> index to ~/.openclaw/workspace/rag-storage/<agent>/<doc_id>/
                          -> future queries retrieve from the graph
```

Do NOT re-implement classification in this skill -- that is owned by MESSENGER.
Do NOT extract-then-discard here -- once indexed, the knowledge graph is the persistent asset.

---

## Prerequisites (Mac mini, as of 2026-04-22)

**Installed and ready:**
- Python 3.14 (system)
- Ollama with `gemma4:26b`, `qwen2.5-coder:32b`, `qwen3-coder-next`, `deepseek-r1:32b`, `qwen3.5:35b` (125GB on disk, 1.5TB free)
- Git

**Missing -- must install before first use:**
- **LibreOffice** (for Office document parsing). Install: `brew install --cask libreoffice`. Required for `.doc/.docx/.ppt/.pptx/.xls/.xlsx`. NOT required for PDF-only workflows.
- **raganything** Python package: `pip3 install --user --break-system-packages 'raganything[all]'`
- **MinerU models** (~3GB). Auto-downloaded on first parse, or manually: see `references/rag-anything/README.md`.
- **Embedding model** via Ollama: `ollama pull nomic-embed-text` (274MB, 768-dim). Required for local inference.
- **Optional vision model** via Ollama for VLM queries: `ollama pull llava` (or `minicpm-v`). Only needed if documents contain images worth analyzing.

See `references/install-guide.md` for the full install playbook with verification steps.

---

## Canonical storage layout

All indexed knowledge graphs live at:

```
~/.openclaw/workspace/rag-storage/<agent-name>/<document-or-corpus-id>/
    working_dir/       (LightRAG knowledge graph + vector store)
    output/            (MinerU-parsed intermediate artifacts)
    manifest.json      (document metadata, source_ref, indexed_at_utc, model versions)
```

One directory per logical corpus per owning agent. Do NOT mix agents' corpora in the same working_dir -- cross-contamination of PHI or proprietary content. Isolation is the rule.

Example paths:
- `~/.openclaw/workspace/rag-storage/messenger/protocol-ABC-123/`
- `~/.openclaw/workspace/rag-storage/scout/property-inspection-456/`

---

## Core workflow

### 1. Index a document

```python
import asyncio
from raganything import RAGAnything, RAGAnythingConfig
from lightrag.llm.openai import openai_complete_if_cache
from lightrag.utils import EmbeddingFunc
import ollama

# Storage path is the agent-specific, corpus-specific directory.
STORAGE = "~/.openclaw/workspace/rag-storage/messenger/protocol-ABC-123"

config = RAGAnythingConfig(
    working_dir=f"{STORAGE}/working_dir",
    parser="mineru",               # high-fidelity PDF parser
    parse_method="auto",           # or "ocr" for scanned PDFs, "txt" for fast text-only
    enable_image_processing=True,
    enable_table_processing=True,
    enable_equation_processing=True,
)

# LLM: Ollama-hosted local model (no external API cost)
async def llm_fn(prompt, system_prompt=None, history_messages=None, **kw):
    return await openai_complete_if_cache(
        "qwen3.5:35b",                                # swap per task
        prompt,
        system_prompt=system_prompt,
        history_messages=history_messages or [],
        api_key="ollama",
        base_url="http://localhost:11434/v1",
        **kw,
    )

# Embeddings: Ollama nomic-embed-text (768-dim, local)
def embed_sync(texts):
    client = ollama.Client(host="http://localhost:11434")
    return [client.embeddings(model="nomic-embed-text", prompt=t)["embedding"] for t in texts]

embedding_func = EmbeddingFunc(
    embedding_dim=768,
    max_token_size=8192,
    func=embed_sync,
)

rag = RAGAnything(config=config, llm_model_func=llm_fn, embedding_func=embedding_func)

await rag.process_document_complete(
    file_path="/path/to/protocol.pdf",
    output_dir=f"{STORAGE}/output",
    parse_method="auto",
)
```

### 2. Query it

```python
# Text-only query -- hybrid retrieval (vector + graph)
answer = await rag.aquery(
    "What are the inclusion/exclusion criteria?",
    mode="hybrid",      # or "naive" (vector only), "local", "global"
)

# Multimodal query -- pass an image/table/equation as context alongside text
answer = await rag.aquery_with_multimodal(
    "Explain this dosing table",
    multimodal_content=[{"type": "table", "content": "<markdown table>"}],
    mode="hybrid",
)

# VLM-enhanced query -- if indexing captured images, the vision model interprets them at retrieval time.
# MANDATORY preflight: fail loud if no vision model is wired up. See VLM loud-fail rule below.
from skills.rag_anything.references.vlm_preflight import assert_vlm_ready
assert_vlm_ready(rag)   # raises VLMNotConfiguredError if not ready -- DO NOT catch and swallow

answer = await rag.aquery(
    "What does the flowchart on page 12 show?",
    mode="hybrid",
    enable_vlm=True,   # safe now -- preflight guaranteed a vision model is reachable
)
```

### 3. Persist and reuse

Once indexed, the knowledge graph is on disk. Subsequent queries reconstruct the RAGAnything instance pointing at the same `working_dir` -- parsing is a one-time cost per document.

---

## Retrieval modes cheat sheet

| Mode | When | Cost |
|---|---|---|
| `naive` | Simple keyword-ish vector search | Cheapest |
| `local` | "Entity-centric" -- questions about specific things in the doc | Low |
| `global` | "Big picture" -- questions about themes, summaries across the whole corpus | Medium |
| `hybrid` | Best default -- blends local + global | Higher |
| `mix` | Like hybrid but also blends naive | Highest |

Default to `hybrid` unless you have a specific reason otherwise. Downgrade to `local` for entity-lookup tasks (e.g., "what is the patient count?").

---

## Agent-specific integration hints

**MESSENGER (clinical research, Joel):**
- After `document_classifier.py` returns `category="protocol"` with high confidence, hand off to this skill for indexing. Store under `~/.openclaw/workspace/rag-storage/messenger/protocol-<study_id>/`.
- Queries: "summarize the I/E criteria", "list all schedule-of-events visits", "what are the primary endpoints"
- PHI hard gate: run `references/phi-gate-checklist.md` BEFORE calling `process_document_complete()`. Log the checklist to `reports/messenger/phi-gate-log-YYYY-MM-DD.md`. No document touches `rag-storage/messenger/` until the checklist is complete and the decision is `INDEX`. Escalation triggers (any EMR export, visit note, first-time sponsor, any doubt about redaction) go to the owner before indexing.
- Retention awareness: knowledge graphs are append-only; per-document deletion is not clean. When a document has a foreseeable deletion trigger (CTA clause, sponsor request), keep it in a single-document corpus so deletion means dropping the `working_dir/` cleanly. Log every deletion in `reports/messenger/corpus-deletions.md`.

**OJU ASA (contracting intelligence, SER):**
- Property inspection reports, insurance PDFs, contractor estimates.
- One corpus per property or per claim makes sense: `~/.openclaw/workspace/rag-storage/scout/claim-<claim_id>/`
- Queries: "what damage is noted on the east elevation", "total estimated cost", "photos of weather impact"

**ORCHESTRATOR / eSource Build coding agents:**
- When implementing features that require "the webapp answers questions about the user's uploaded protocol", this skill is the retrieval backend. Frontend uploads -> backend indexes via rag-anything -> frontend queries.

---

## Dependency quick-install (Mac mini)

```bash
# System-level
brew install --cask libreoffice

# Python (user site, since PEP 668 on managed Python 3.14)
pip3 install --user --break-system-packages 'raganything[all]' ollama python-dotenv

# Ollama models (one-time pulls)
ollama pull nomic-embed-text   # embeddings, 274MB, required
ollama pull llava              # vision, 4.4GB, optional (only if VLM queries needed)

# Verify
python3 -c "from raganything import RAGAnything; rag=RAGAnything(); print('OK' if rag.check_parser_installation() else 'FAIL')"
```

See `references/install-guide.md` for the exact commands, expected output, and what to do if MinerU model downloads fail.

---

## Known gotchas

1. **Office documents need LibreOffice on PATH.** The skill converts `.docx` → PDF → MinerU parse. No LibreOffice means silent failure on Office inputs.
2. **Ollama embedding API is different from OpenAI's.** Must use the `ollama` Python package directly (not `openai_embed` helper). See the `ollama_integration_example.py` pattern in the cloned repo.
3. **MinerU first run is slow.** It downloads ~3GB of layout models. Warm up before batch processing.
4. **The knowledge graph is append-only in normal use.** Re-indexing the same document creates duplicate entities. To refresh a doc, delete the `working_dir` and re-run.
5. **VLM loud-fail rule.** Never allow `enable_vlm=True` to degrade silently to text-only. Before any VLM query, call `assert_vlm_ready(rag)` from `references/vlm-preflight.py`. It raises `VLMNotConfiguredError` if no vision model is reachable (no `vision_model_func` attached, and no Ollama vision model installed). Do not catch and swallow that exception -- fix the config, then retry. A silent-degraded VLM answer looks correct and is not, which is the worst possible failure mode.
6. **Default embedding dim must match the model.** `nomic-embed-text` is 768-dim. If you switch to `mxbai-embed-large` that is 1024-dim. Mismatches corrupt the vector store silently.

---

## References inside this skill

- `references/install-guide.md` -- exact commands to install dependencies on Mac mini, with verification
- `references/integration-patterns.md` -- per-agent integration examples (MESSENGER, OJU ASA, ORCHESTRATOR)
- `references/README.md` -- upstream repo pointer and license summary

Upstream source: `~/.openclaw/workspace/references/rag-anything/` -- examples, docs, full code. Treat as read-only reference; do not edit.

---

## What this skill does NOT own

- **Document classification and triage** -- MESSENGER's `document_classifier.py` owns that.
- **Web page scraping** -- `firecrawl-*` skills.
- **Plain-text PDF extraction for one-shot classification** -- existing `pdfplumber` / `python-docx` usage in the MESSENGER pipeline.
- **Model routing and cost decisions** -- `skills/model-router/SKILL.md`.
- **The model-router footer and transparency rules** -- live in SOUL.md; this skill does not restate them.

When any of those topics arise inside a workflow that uses this skill, link out. Do not duplicate the doctrine here.

## Known Gotchas

- Large PDFs (>50MB) may require chunking before indexing
- OCR quality depends on document clarity
- Image extraction from Office formats not guaranteed
- Query latency increases with corpus size (>10K documents)

---

## See Also (Cross-References)

**RAG and content processing:**
- [[skills/security/SKILL.md]] -- security requirements for external content
- [[AGENTS.md#External Content Processing (SECURITY MANDATORY)]] -- mandatory security checklist
