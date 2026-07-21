# agaas-nebula

**A starter kit for building your own governed, self-running agentic operating
system.** Distilled from a battle-tested private workspace into a clean,
brand-neutral blueprint you can point your own agent at and grow from.

This is not a framework you install. It is a **doctrine + toolbox + master
prompt**. You connect your coding agent to this repo, it reads the master
prompt, and it helps you build YOUR system -- your agent names, your models,
your goals.

---

## 60-second quickstart

1. **Clone it** into your workspace.
2. **Copy `.env.example` to `.env`** and fill in only the providers you use
   (or none at all if you run local models via Ollama). `.env` is gitignored
   and never committed.
3. **Point your agent at [`MASTER_PROMPT.md`](MASTER_PROMPT.md).** Tell it:
   *"Read MASTER_PROMPT.md and let's begin."*
4. Answer its three opening questions (what job, what hardware, what agent
   names) and it will stand up your first agent.

That is it. Everything else the agent learns from the repo.

---

## What is in here

| Path | What it is |
|---|---|
| [`MASTER_PROMPT.md`](MASTER_PROMPT.md) | **Start here.** The standing brief your agent reads every session. |
| [`AGENTS.md`](AGENTS.md) | Operational source of truth: how agents boot, route, and behave. |
| [`CLAUDE.md`](CLAUDE.md) | The thinking discipline (works for any capable coding agent, not just one vendor). |
| `doctrine/` | The operating manual: philosophy, architecture, model router, agent design, PR pipeline, reasoning, loop engineering, context economy, security. |
| `skills/` | **106 reusable capability packs** (see [`skills/INDEX.md`](skills/INDEX.md)) spanning reasoning, agent patterns, web automation (the full Firecrawl suite), RAG/knowledge search, security testing, engineering discipline (TDD, root-cause, code review), marketing/SEO, and more. The **reasoning stack** is the crown jewel; `skill-creator/` teaches you to write your own. |
| `tools/` | **28 runnable helpers**: the reasoning tools, a secret scanner, skill-management utilities, validators, and agent-discipline tools. |
| `n8n-workflows/` | Clean, importable workflow templates for the workflow-engine layer (scheduled digests, webhook-to-agent routing). |
| `templates/` | Fill-in scaffolds: a new agent, a new skill, a channel bootstrap, a model-router config. |
| `config/` | Example configuration to copy and adapt. |

## The three phases it takes you through

1. **Vibe -> AgaaS** -- turn a hunch into one small agent that actually runs.
2. **Let there be order** -- give the system a governance pipeline so it scales
   without breaking.
3. **Loop engineering** -- make it watch and heal itself so you stop
   babysitting.

## Design principles

- **Brand-neutral on models.** Local (Ollama) or cloud or mixed -- models are
  configuration, never hardcoded. Strong hardware runs fully offline with zero
  API keys.
- **Secrets never enter the repo.** `.env` is the only home for keys and it is
  gitignored; the doctrine forbids agents from ever surfacing them.
- **Reasoning is tool-backed, not vibes.** Material decisions run through a
  set-theory / first-principles / socratic toolkit that makes the reasoning
  checkable.
- **Nothing here is scripture.** Every name, agent, and model is a placeholder
  for what fits you. The skills are a curated, sanitized library -- keep the
  ones you want, delete the rest, add your own.

## License

MIT -- see [`LICENSE`](LICENSE). Use it, fork it, share it with your friends.
