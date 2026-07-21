# Limitations: When to Use Something Else

### FTS5 is Great For:

- **5-1000 documents** -- FTS5 indexing is fast
- **Sub-500ms queries** -- In-memory cache is the bottleneck, not query time
- **Simple Boolean queries** -- AND, OR, NOT, phrases
- **No external dependencies** -- Works on M4 Pro, in Ollama, everywhere
- **Low latency requirements** -- No network hops

### Upgrade to Elasticsearch or OpenSearch When:

- **10,000+ documents** -- FTS5 indexes grow quadratically; Elasticsearch is linear
- **Complex NLP** -- Elasticsearch has analyzers, synonyms, boosting out of the box
- **Distributed search** -- Multiple servers searching the same index
- **Relevance tuning** -- Need per-field boosting, decay functions, script scoring
- **Monitoring & analytics** -- Real-time search statistics and slow query logs

**Bottom line:** FTS5 is your default. Elasticsearch is your upgrade path, not your starting point.

---
