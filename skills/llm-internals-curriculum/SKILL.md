---
name: llm-internals-curriculum
description: >-
  Navigate LLM implementation fundamentals as a reference curriculum, especially
  tokenization, attention, GPT blocks, pretraining, finetuning, and evaluation.
  Use this skill for education, design reviews, or local experiments, not for
  production foundation-model training by default.
version: 1.0.0
author: ASA
trigger-phrases:
  - "learn LLM internals"
  - "LLMs from scratch"
  - "explain attention implementation"
  - "tokenizer training reference"
  - "local model training curriculum"
metadata:
  domains:
    - llm-education
    - reference
  owns:
    - LLM internals learning path
    - model training experiment guardrails
---

# LLM Internals Curriculum

Use this skill when the workspace needs a structured learning path for how LLMs work internally. The skill is a **reference map**, not a production training directive. Heavy training jobs, dataset downloads, or model-weight experiments require separate resource and privacy review.

| Topic | Learn For | Do Not Treat As |
|---|---|---|
| Tokenization | Understanding text to token conversion | A production tokenizer migration plan |
| Attention | Understanding context mixing | A reason to rewrite model serving |
| GPT blocks | Architecture literacy | A new default model stack |
| Pretraining | Cost and data intuition | A workspace production job |
| Finetuning | Adaptation patterns | Approval to train on private data |
| Evaluation | Measuring behavior | Replacement for existing agent eval gates |

## Guardrails

Keep experiments synthetic or public-domain by default. Do not train on workspace secrets, customer records, Slack exports, emails, or private repositories unless the user explicitly approves the data class and storage location. Use small scripts and notebooks only in sandboxed paths until a project-specific plan exists.

## References

- External source reviewed: `rasbt/LLMs-from-scratch`
- `skills/agent-observability-evaluation/SKILL.md`
- `skills/security/SKILL.md`
- `skills/meta-tool-governance/META_TOOL_REVIEW_DOCTRINE.md` — review model-training tools before any production or resource-intensive experiment.
