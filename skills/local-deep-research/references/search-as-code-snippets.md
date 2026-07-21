# Search-as-Code (SaC) Snippet Library

Parameterized templates for composing search primitives in code instead of N sequential tool calls. Each template returns a computed answer to agent context -- no raw intermediate results.

**Doctrine:** batch in code, dedup and rank locally, context sees only the computed answer.

**Prerequisites:** Exa gateway plugin (auto-enabled by openclaw 2026.7.1, `EXA_API_KEY` set). Gateway base URL defaults to `http://localhost:18789/plugins/exa/search`.

---

## 1. Batch Fanout (multi-query parallel search)

Run N search queries in code, collect all results, dedup by URL, score-rank, return top K.

```python
{{params | batch_fanout}}
import subprocess, json

# --- CONFIG ---
QUERIES = [
    "site:bbb.org/the-city contracting",
    "site:yellowpages.com contracting contractors the-city",
    "site:nextdoor.com groups contracting the-city",
]
EXA_GATEWAY = "http://localhost:18789/plugins/exa/search"
NUM_PER_QUERY = 10
TOP_K = 5
# --- END CONFIG ---

all_results = []
for q in QUERIES:
    r = subprocess.run(
        ["curl", "-s", EXA_GATEWAY,
         "-H", "Content-Type: application/json",
         "-d", json.dumps({"query": q, "numResults": NUM_PER_QUERY})],
        capture_output=True, text=True, timeout=15
    )
    try:
        all_results.extend(json.loads(r.stdout).get("results", []))
    except (json.JSONDecodeError, KeyError):
        pass

# Dedup by URL
seen = set()
deduped = []
for r in sorted(all_results, key=lambda x: x.get("score", 0), reverse=True):
    if r.get("url") not in seen:
        seen.add(r["url"])
        deduped.append(r)

# Top K results to context
for r in deduped[:TOP_K]:
    print(f"{r['title']}  {r['url']}  score={r.get('score',0)}")
```

**Parameters:**

| Slot | Description |
|---|---|
| `QUERIES` | List of search query strings |
| `EXA_GATEWAY` | Exa gateway endpoint URL |
| `NUM_PER_QUERY` | Results per query (default 10) |
| `TOP_K` | Best results to emit to context (default 5) |

---

## 2. Cross-Source Dedup

Merge results from multiple search sources, remove duplicates by URL, preserve best score.

```python
{{params | cross_source_dedup}}
import json

# --- CONFIG ---
SOURCES = [
    {"label": "exa_web", "data": [...]},   # populated by batch fanout
    {"label": "exa_news", "data": [...]},
]
SCORE_FIELD = "score"
# --- END CONFIG ---

def dedup_sources(sources, score_field="score"):
    """Merge multiple source lists, dedup by URL, keep highest score."""
    by_url = {}
    for src in sources:
        for item in src.get("data", []):
            url = item.get("url")
            if not url:
                continue
            score = item.get(score_field, 0) if score_field else 0
            if url not in by_url or score > by_url[url].get(score_field, 0):
                by_url[url] = item
    return sorted(by_url.values(), key=lambda x: x.get(score_field, 0), reverse=True)

merged = dedup_sources(SOURCES, score_field=SCORE_FIELD)
print(f"Total unique results: {len(merged)}")
```

**Parameters:**

| Slot | Description |
|---|---|
| `SOURCES` | Array of `{label, data}` objects |
| `SCORE_FIELD` | Key to sort/keep-best by (default `"score"`) |

---

## 3. Local Ranking / Truncation

Score, filter by threshold, and truncate a result set before emitting to context.

```python
{{params | local_ranking_truncation}}
import json

# --- CONFIG ---
RESULTS = []                              # populated by batch fanout or dedup
SCORE_THRESHOLD = 0.3                     # minimum score (0-1)
MAX_RESULTS = 5                           # max items to emit
SORT_REVERSE = True                       # highest score first
SCORE_FIELD = "score"
# --- END CONFIG ---

def rank_and_truncate(items, score_field="score", threshold=0.0, max_results=10, reverse=True):
    filtered = [
        i for i in items
        if i.get(score_field, 0) >= threshold
    ]
    filtered.sort(key=lambda x: x.get(score_field, 0), reverse=reverse)
    return filtered[:max_results]

ranked = rank_and_truncate(
    RESULTS,
    score_field=SCORE_FIELD,
    threshold=SCORE_THRESHOLD,
    max_results=MAX_RESULTS,
    reverse=SORT_REVERSE
)
print(f"Emitting {len(ranked)} results to context")
for r in ranked:
    print(json.dumps(r))
```

**Parameters:**

| Slot | Description |
|---|---|
| `RESULTS` | Input result list |
| `SCORE_THRESHOLD` | Minimum score filter (default 0.3) |
| `MAX_RESULTS` | Max items to emit (default 5) |
| `SORT_REVERSE` | Highest score first (default true) |
| `SCORE_FIELD` | Key to score/sort by (default `"score"`) |

---

## 4. Multi-Angle Aggregation

Query from N topical angles, dedup headlines, return one aggregated summary line.

```python
{{params | multi_angle_aggregation}}
import subprocess, json

# --- CONFIG ---
ANGLES = [
    "breaking news the-city contracting regulations 2026",
    "Texas HB 1234 contracting contractor licensing",
    "storm season the-city roof damage claims",
]
EXA_GATEWAY = "http://localhost:18789/plugins/exa/search"
HEADLINES_PER_ANGLE = 3
# --- END CONFIG ---

headlines = []
for angle in ANGLES:
    r = subprocess.run(["curl", "-s", EXA_GATEWAY,
        "-H", "Content-Type: application/json",
        "-d", json.dumps({"query": angle, "numResults": HEADLINES_PER_ANGLE})],
        capture_output=True, text=True, timeout=15)
    try:
        for item in json.loads(r.stdout).get("results", [])[:HEADLINES_PER_ANGLE]:
            headlines.append(item.get("title",""))
    except (json.JSONDecodeError, KeyError):
        pass

# Dedup + one-line summary (only this line enters agent context)
unique = list(dict.fromkeys(h for h in headlines if h))
print(f"Collected {len(unique)} unique headlines across {len(ANGLES)} angles")
```

**Parameters:**

| Slot | Description |
|---|---|
| `ANGLES` | Topical query angles |
| `EXA_GATEWAY` | Exa gateway endpoint URL |
| `HEADLINES_PER_ANGLE` | Headlines fetched per angle (default 3) |

---

## Composition Notes

- **Common pipeline:** Batch Fanout -> Cross-Source Dedup -> Local Ranking/Truncation -> answer to context.
- **Multi-angle** is a specialization: fanout is by topic angle, dedup is by headline, output is one summary line.
- All templates use Python + `subprocess` + local `json` -- no npm dependencies, no extra services.
- Gateway is `localhost:18789/plugins/exa/search` -- auto-enabled, no additional deployment.

---
Part of: [[skills/local-deep-research/SKILL.md]]
