# Glossary

| Term | Meaning |
|------|---------|
| **FTS5** | Full-Text Search module in SQLite. Inverted index + Boolean operators. |
| **BM25** | Ranking algorithm. Accounts for term frequency, inverse document frequency, and document length. |
| **IDF** | Inverse Document Frequency. Rarer terms are worth more. |
| **TF** | Term Frequency. How often a term appears in a document. |
| **Stemming** | Reducing words to root form (running → run, porter → porter). |
| **Phrase Search** | Match exact contiguous sequence (e.g., "clinical trial"). |
| **Proximity** | Terms must appear within N words of each other (e.g., NEAR/10). |
| **RRF** | Reciprocal Rank Fusion. Combine multiple ranking strategies. |
| **Inverted Index** | Map from word → list of documents containing that word. |
| **Virtual Table** | SQLite table that doesn't store data directly (FTS5 tables are virtual). |
| **Rebuild** | Force FTS5 to rescan raw table and update index. |

---
