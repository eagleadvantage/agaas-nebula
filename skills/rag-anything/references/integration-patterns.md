# Integration Patterns -- RAG-Anything per Fleet Agent

Concrete integration examples for each agent currently expected to benefit from multimodal RAG.

## MESSENGER -- Clinical Research Documents

**Use case:** Joel sends protocols, CTAs (Clinical Trial Agreements), SOAs (Schedule of Assessments), sponsor guidelines, site documents. Currently MESSENGER classifies them. Next-generation workflow: after classification, if the document warrants deep retrieval, index it.

**Handoff point:** Inside `agents/messenger/bin/document_classifier.py`, after the `classification` dict is returned:

```python
# pseudocode -- do not paste verbatim without adapting to MESSENGER conventions
if classification["category"] == "protocol" and classification["confidence"] > 0.8:
    study_id = classification.get("extracted_fields", {}).get("protocol_number", "unknown")
    storage_path = Path.home() / ".openclaw/workspace/rag-storage/messenger" / f"protocol-{study_id}"
    from raganything_integration import index_document_for_messenger
    await index_document_for_messenger(
        file_path=raw_file_path,
        storage_path=storage_path,
        document_metadata={
            "study_id": study_id,
            "source_event_id": envelope["received_event_id"],
            "classified_at_utc": iso_utc(),
        },
    )
```

Create the helper at `agents/messenger/bin/rag_integration.py` when implementing. It lives in MESSENGER's bin/, not in this skill.

**Queries typical for Joel's workflow:**
- "What are the I/E criteria for this study?"
- "Summarize the schedule of events."
- "What is the primary endpoint and how is it measured?"
- "Cross-reference this new protocol with the last three we indexed -- what's different?"

**PHI safety:** NEVER index a document containing live patient identifiers without confirming the intake stage has redacted or confirmed them as dummy data. `skills/security/SKILL.md` owns the general PHI doctrine; link to it in any code path that indexes patient-adjacent content.

**Storage convention:**
```
~/.openclaw/workspace/rag-storage/messenger/
    protocol-<study_id>/          # one per study protocol
    cta-<sponsor>-<year>/         # CTAs organized by sponsor + year
    sop-<topic>/                  # internal SOPs
```

---

## OJU ASA -- contracting Property Intelligence

**Use case:** Property inspection reports, weather/storm damage photos, insurance claim PDFs, contractor estimates. Eagle Advantage lead intelligence.

**Handoff point:** When a new property enters the scoring pipeline, collect all associated documents (inspection report, roof photos, prior claims) and index them as a single corpus per property.

**Queries typical for OJU ASA workflow:**
- "What damage is noted on the east elevation?"
- "Which photos show weather impact > golf-ball size?"
- "Total estimated replacement cost."
- "Has this property had a prior claim? When?"
- "Compare this property's damage pattern against the cluster of 5 properties from the June 2025 storm."

**Storage convention:**
```
~/.openclaw/workspace/rag-storage/scout/
    property-<address_hash>/      # per-property corpus
    claim-<claim_id>/             # per-claim corpus
    storm-<yyyy-mm-dd>-<region>/  # per-storm regional cluster
```

**VLM matters here.** Roof damage is primarily visual. Enable `vision_model_func` with llava or gpt-4o so queries like "show me all the weather impacts" actually work against image content.

---

## ORCHESTRATOR / Coding Agents (Eagle Advantage, eSource Build)

**Use case:** A webapp lets the end user upload a document and ask questions. The coding agent building the feature needs a reliable retrieval backend.

**Architecture:**
```
user uploads document
  -> frontend POST to backend
  -> backend indexes via rag-anything into per-user, per-doc storage
  -> backend returns doc_id
  -> frontend queries with doc_id + question
  -> backend calls aquery(), returns answer + citations
```

**Storage convention:**
```
~/.openclaw/workspace/rag-storage/<app-name>/
    user-<user_id>/doc-<doc_id>/
```

**Do NOT bake rag-anything into the webapp's runtime without a plan for:**
- Cold-start latency (MinerU + Ollama both add multi-second startup)
- Concurrent indexing (rate-limit per user)
- Index lifecycle (when does it age out? who pays for storage?)

These are platform concerns, not this skill's -- link to the hosting decision doc when building.

---

## coordinator -- a company

Use case: Design inspiration PDFs, vendor catalogs, project proposals. Lower priority than MESSENGER or OJU ASA, but a clean fit when it comes up. Storage: `~/.openclaw/workspace/rag-storage/coordinator/<corpus>/`. VLM is optional but likely useful -- interior design is visual.

---

## personal-os -- Personal Operating System

Unlikely to need multimodal RAG for email/calendar. If a personal doc intelligence use case emerges (e.g., "index my tax docs"), use this skill with strict isolation. PII handling applies.

---

## Shared rules across all agents

1. **Storage isolation is mandatory.** Never share a `working_dir` across agents.
2. **Manifest every corpus.** Each `rag-storage/<agent>/<corpus>/` MUST have a `manifest.json` with: `source_ref`, `indexed_at_utc`, `model_versions`, `document_count`, `agent_owner`.
3. **Do not re-index.** Check the manifest before processing a document twice.
4. **Costs are local, but not free.** Each query hits Ollama. First query against a cold model ~30s, subsequent ~2-5s. Batch when possible.
5. **No cross-agent queries without explicit permission.** If MESSENGER needs something in OJU ASA's corpus, go through the owner.

---
Part of: [[skills/rag-anything/SKILL.md]]
