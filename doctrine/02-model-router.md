# 02 -- The Model Router: Brand Neutrality as Law

The single most important design decision in the whole system, and the one
people get wrong most often. **Models are configuration. They are never
hardcoded into logic.**

## Why this is a hard rule

The model landscape changes weekly. A new frontier model drops, a price
collapses, a provider has an outage. If your agents reference a specific model
by name in their code, every one of those events becomes a code change in
dozens of places. If model choice flows through ONE config file, every one of
those events is a one-line edit.

Worse: hardcoding a vendor makes your system unportable. Your friend with a
strong local box wants to run everything on Ollama with zero API keys. Your
friend on a laptop wants cheap cloud models. The SAME architecture must serve
both, and it only can if the model is a setting, not an assumption.

## The router config (the one source of truth)

All model choice lives in `config/model-router.json` (copy from
`config/model-router.example.json`). It defines **classes of work**, and each
class has a chain: a primary model plus fallbacks. Logic references the CLASS,
never the model. Example shape:

```json
{
  "REASONING":  { "primary": "<strong model>",  "fallbacks": ["<...>"] },
  "BULK":       { "primary": "<cheap/local>",    "fallbacks": ["<...>"] },
  "CODE":       { "primary": "<coding model>",   "fallbacks": ["<...>"] }
}
```

An agent doing heavy reasoning asks for the `REASONING` class; a bulk-tagging
loop asks for `BULK`. Swapping what `REASONING` means is one edit.

## The three deployment scenarios (all first-class)

### All-local (strong hardware, zero keys, full privacy)
Point every class at Ollama models. No `.env` API keys needed at all. This is
the most private and cheapest option and the reference config ships an
all-local variant. Reserve your biggest local model for `REASONING`, a small
fast one for `BULK`.

### All-cloud
Direct provider keys where you have them; an aggregator (OpenRouter-style,
one key -> many models) where you want breadth. Direct-provider is usually
cheaper and lower-latency than routing the same model through an aggregator --
prefer it when you hold the key.

### Mixed (the pragmatic default for most)
Cheap/bulk work goes local or to a cheap cloud model; hard reasoning goes to a
strong cloud model. You pay for intelligence only where it changes the answer.

## The discipline for changing models

When a new or cheaper model appears, the correct sequence is:
1. **Access-test it on the human's REAL tasks** -- not a public benchmark. A
   headline score on someone else's task mix tells you little about yours.
2. **Run the decision through the reasoning stack** ([[doctrine/05-reasoning-stack.md]])
   -- capability-per-dollar vs the current slot, with evidence.
3. **Propose a one-line router change** with that evidence and get the human's
   explicit approval.
4. Never a silent swap. Never a code rewrite.

## Anti-patterns to refuse

- Hardcoding `model="some-specific-model"` anywhere in agent logic.
- A single global model with no per-class routing ("just use the good one for
  everything") -- wasteful on bulk work, and brittle when that one model is down.
- Trusting a benchmark leaderboard as a reason to switch without an access test
  on real tasks.
- Treating any one vendor as permanent. The router exists precisely so no
  vendor is.
