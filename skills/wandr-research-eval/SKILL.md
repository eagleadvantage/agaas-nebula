---
name: wandr-research-eval
description: >-
  Evaluate the fleet's research capability against Perplexity's WANDR benchmark
  (github.com/perplexityai/wandr, Apache 2.0, released 2026-07-14). WANDR scores
  "wide research" -- broad discovery, extensive enrichment, systematic extraction,
  entity disambiguation, evidence-backed synthesis -- across provider endpoints
  (OpenAI, Anthropic, Perplexity, Exa, Parallel, Gemini Deep Research). Use when
  RESEARCHER needs hard numbers on which research provider/model to route intel tasks
  to, when the model-freshness loop surfaces a new research-capable model, or when
  the owner asks how good our research stack actually is. Triggers: "run wandr",
  "benchmark research agents", "evaluate research providers", "which provider is
  best for research".
version: 1.1.0
author: ASA
trigger-phrases:
  - "run wandr"
  - "wandr benchmark"
  - "benchmark research agents"
  - "evaluate research providers"
  - "research provider eval"
---

# WANDR Research Eval -- benchmark the research stack, don't guess

WANDR is Perplexity's benchmark for wide research, open-sourced 2026-07-14
(Apache 2.0). It is an EVALUATION harness, not a research tool: it runs research
tasks against provider endpoints and scores the outputs. Perplexity's own
"Search as Code" architecture scores 0.386 vs 0.152 for the next-best system on
it, and the benchmark is deliberately unsaturated.

## MECE boundaries (what this skill is NOT)

- NOT deep research execution -- that is [[local-deep-research]] (reports,
  knowledge bases) and [[autoresearch]] (goal-directed iteration).
- NOT model discovery -- that is RESEARCHER's OpenRouter delta scan in the
  model-freshness loop.
- This skill OWNS: scoring research capability with WANDR, and turning scores
  into router-change evidence for the [[model-router]] pipeline.

## Cost ladder -- always start at the bottom

| Config | What runs | When to use |
| --- | --- | --- |
| `configs/smoke.yaml` | 1 smoke task, 1 low-effort endpoint | First run, plumbing check |
| `configs/smoke-all.yaml` | 1 smoke task, all endpoints, low/fast | Provider integration check |
| `configs/validation.yaml` | 2 representative tasks, all endpoints | Standard comparison run |
| `configs/wandr.yaml` | Full scored task set, all endpoints | Full benchmark -- OWNER APPROVAL REQUIRED (real spend) |

Even `smoke` makes PAID OpenAI + Perplexity API calls. Never run `wandr.yaml`
without an explicit owner go in Slack (Approval Semantics clause applies).

## Requirements (preflight enforces all of this)

- Python 3.12, `uv`, Docker daemon running.
- Keys in `~/.openclaw/workspace/.env` (operator pastes; helpers READ ONLY,
  never print values): `OPENAI_API_KEY` (judge + smoke solver; present).
  `ANTHROPIC_API_KEY` and `EXA_API_KEY` (present) add those providers to
  comparison runs. `PARALLEL_API_KEY`, `GEMINI_API_KEY`, `E2B_API_KEY` are NOT
  wanted (owner ruling 2026-07-14: no new paid services).
- NO Perplexity key, ever (same ruling). The verifier's page fetching runs
  through the local shim `tools/wandr-fetch-shim.py` instead: it implements the
  4 Agent-API endpoints `FetchClient` calls, backed by plain HTTP + local HTML
  extraction. `WANDR_FETCH_BASE_URL=http://host.docker.internal:<port>` points
  the in-container verifier at it and `PERPLEXITY_API_KEY=dummy-local-shim-key`
  satisfies the non-empty check. The shim's `FETCH <url> -> <status>` stderr
  log is the proof that zero Perplexity API traffic occurred.
- Because our fetcher differs from Perplexity's, scores are valid for INTERNAL
  provider comparison over time -- never quote them against Perplexity's
  published leaderboard numbers.
- The benchmark clone lives OUTSIDE the workspace at
  `~/.openclaw/benchmarks/wandr` (runtime artifact, never versioned here).

## How to run

```bash
# 1. Preflight: toolchain + key presence (names only), clone/update benchmark,
#    start the local fetch shim, write the clone's .env (shim URL + dummy key
#    + existing provider keys). Exit 0 = ready, 2 = missing deps.
bash skills/wandr-research-eval/scripts/preflight.sh

# 2. Cheapest end-to-end (OpenAI judge/solver tokens only, cents):
cd ~/.openclaw/benchmarks/wandr && ./scripts/wandr smoke-local

# 3. Comparison run (providers limited to keys on hand):
./scripts/wandr run -y -c configs/validation.yaml

# Shim evidence check (acceptance): every page the verifier graded appears as
# a FETCH line; nothing ever calls api.perplexity.ai.
grep FETCH ~/.openclaw/logs/wandr-fetch-shim.log | tail
```

Results land under `jobs/` in the clone. Digest them -- do not read raw run
output into context (`tools/ctx/digest.py --file <results>`); report scores per
endpoint, cost, and a one-line routing recommendation.

## Loop integration

1. Run `validation.yaml` when RESEARCHER's freshness loop flags a new
   research-capable model or provider.
2. Post the score table to #intel (C0AUAG2V18X); if a provider beats the current
   intel-task routing, file a router-change proposal through the WATCHER
   pipeline exactly like the model-freshness loop does (PRs #146/#147 pattern).
3. Log each run's config, date, and topline scores in
   `reports/wandr/` (one dated markdown file per run) so score history survives.

## Known sharp edges

- First local run builds a Docker task image -- slow; do not misread as hang.
- The upstream README clones `ppl-ai/wandr`; the canonical repo is
  `perplexityai/wandr` -- preflight pins the canonical URL.
- The harness reads `.env` as dotenv data (never executes it). Still: point it
  at its OWN `.env` inside the clone, never at the workspace `.env` -- copy only
  the keys the chosen config needs.
