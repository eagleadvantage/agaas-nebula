# PHI Hard Gate -- Pre-Index Checklist

**Owner:** MESSENGER (Scarlet Ibis)
**Scope:** Any document originating from a-company Research, a clinical trial sponsor, or any source that may contain patient data.
**Rule:** A document cannot enter `rag-storage/messenger/` until every box below is checked. No exceptions. If any box is unchecked or uncertain, STOP and escalate to the owner.

---

## Why this gate exists

`rag-anything` writes indexed content to disk as a persistent knowledge graph + vector store. Once indexed, PHI is embedded in graph entities, vector chunks, and MinerU intermediate artifacts. Partial deletion is not reliable -- the only safe remediation is full corpus deletion and re-index. Therefore PHI must be caught **before** indexing, not after.

This gate is HIPAA-aligned but not a substitute for a signed BAA or formal compliance review. When in doubt, do not index.

---

## The 18 HIPAA identifiers (Safe Harbor)

A document is considered to contain PHI if it includes any of these, tied to an individual:

1. Names
2. Geographic subdivisions smaller than state (street, city, county, ZIP -- except first 3 digits of ZIP if pop > 20,000)
3. All dates directly related to an individual (birth, admission, discharge, death) -- except year
4. Ages over 89 (or any date that implies age > 89)
5. Phone numbers
6. Fax numbers
7. Email addresses
8. Social Security numbers
9. Medical record numbers (MRN)
10. Health plan beneficiary numbers
11. Account numbers
12. Certificate / license numbers
13. Vehicle identifiers (VIN, license plate)
14. Device identifiers / serial numbers
15. Web URLs tied to the individual
16. IP addresses tied to the individual
17. Biometric identifiers (fingerprints, voice prints)
18. Full-face photographs and comparable images
19. Any other unique identifying number, characteristic, or code

Subject IDs assigned within a study (e.g. `SUBJ-0042`) are NOT PHI on their own, UNLESS the document also contains the key linking that ID to an individual. Treat study-level documents (protocols, CTAs, IRB approvals) as low-risk. Treat visit documents, source data, and EMR exports as high-risk until proven otherwise.

---

## Pre-index checklist

Copy this block into the handoff ticket / log line before calling `process_document_complete()`:

```
Document: <file path>
Source: <email | sponsor portal | Joel direct | other>
Sponsor: <sponsor name, if known>
Protocol/Study ID: <if known>
Indexing agent: MESSENGER
Target corpus: rag-storage/messenger/<corpus-id>/

[ ] Document type identified (protocol | CTA | IB | ICF | SoA | amendment | other: ___)
[ ] Document scanned for the 18 HIPAA identifiers
[ ] No patient-identifying data present, OR confirmed redacted by sponsor, OR scrubbed locally
[ ] If scrubbed locally: scrub method recorded (tool, date, reviewer)
[ ] Sponsor confidentiality clause reviewed (OK to index to local KG? any deletion triggers?)
[ ] Retention policy noted (corpus lifespan, deletion trigger if CTA requires it)
[ ] Corpus ID is specific to this study/claim (no cross-study mixing)
[ ] the owner or Joel has signed off on first-index for this sponsor (one-time, per sponsor)

Decision: INDEX | HOLD | ESCALATE
Signed: MESSENGER @ <UTC timestamp>
```

If `Decision` is anything other than `INDEX`, do not call the indexing API. Write the checklist to `reports/messenger/phi-gate-log-YYYY-MM-DD.md` and message the owner.

---

## What "scrubbed locally" means

If a document arrives with PHI and Joel has authorized local redaction:

1. Redact with a reviewable tool. Recommended: `pypdf` + a regex-based scrubber, with human review of the output.
2. Save the scrubbed copy to `agents/messenger/scrubbed/<original-name>-scrubbed-YYYYMMDD.pdf`.
3. Diff the original page count to the scrubbed page count -- must match.
4. Spot-check 3 random pages for missed identifiers before indexing.
5. Index only the scrubbed copy. Never index the original.
6. Log both paths and the SHA-256 of each in the manifest.

If this process feels like too much for a given document, it probably is -- that is a signal to escalate, not to shortcut.

---

## Retention & deletion

LightRAG knowledge graphs are append-only in normal use. To delete a document's contribution:

1. The only reliable method is to delete the entire `working_dir/` and re-index the corpus without the target document.
2. Record the deletion in `reports/messenger/corpus-deletions.md` with: corpus ID, document removed, reason, requester, UTC timestamp.
3. If the deletion is driven by a CTA clause or sponsor request, preserve the requester's email/message as evidence.

Plan for this up front: keep one document per corpus when a per-document deletion is foreseeable (e.g., sponsor data), and group documents in a shared corpus only when they share the same retention profile.

---

## Escalation triggers (STOP and ask the owner)

- Any document that contains names + medical context
- Any EMR export, visit note, lab result, or imaging report
- Any document from a sponsor the fleet has never indexed before (first-index review)
- Any document whose sponsor confidentiality clause has not been read
- Any uncertainty about whether redaction is complete

"When in doubt, do not index" is the default. A delayed index is recoverable. A leaked identifier is not.

---
Part of: [[skills/rag-anything/SKILL.md]]
