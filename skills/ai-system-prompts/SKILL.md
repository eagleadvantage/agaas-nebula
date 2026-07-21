---
name: ai-system-prompts
description: >-
  Reference library of real-world AI system prompts (Claude, ChatGPT, Gemini,
  Manus). Use when designing or refining system prompts for our own agents to
  understand industry best practices and behavior shaping.
version: 1.0.0
author: ASA
trigger-phrases:
  - "ai system prompts"
---

# AI System Prompts Reference

This skill provides access to a comprehensive archive of 60 system prompts from 25 AI models and agents, extracted from the CL4R1T4S repository.

## What You Have

**Local Reference Library:** `skills/ai-system-prompts/references/`
- 60 system prompt files (mostly `.txt` and `.md` formats)
- 25 AI model/agent categories
- Complete manifest file: `CLARITAS_EXTRACTION_MANIFEST.md`
- Extraction date: 2026-06-13
- Source: https://github.com/elder-plinius/CL4R1T4S

### Coverage by Model

**Comprehensive (5+ files):**
- Anthropic (Claude variants): 12 files
- OpenAI (ChatGPT/GPT models): 10 files
- XAI (Grok): 5 files

**Extensive (3-4 files):**
- Cursor, Devin, Google (Gemini), Replit: 3 files each

**Standard (1-2 files):**
- Bolt, Cline, DIA, Factory, Hume, Lovable, Manus, Meta, Minimax, Mistral, Moonshot, Multion, Perplexity, Samedev, Vercel, Windsurf: 1-2 files each

**No files in source (empty directories):**
- Brave, Cluely

## Purpose

Use this reference when:
- Designing a new agent's `SOUL.md` or `CHANNEL_BOOTSTRAP.md`
- Refining an existing agent's behavior or constraints
- Understanding how leading AI companies and tools structure system prompts
- Learning patterns for tool use, constraint framing, persona definition, and boundary setting

## How to Use

### Quick Start
1. Browse `references/` directory by model name
2. Read the prompt file that matches your use case (e.g., `references/CURSOR/Cursor_2.0_Sys_Prompt.txt` for agent tool architecture)
3. Identify patterns: How are constraints phrased? How are tools described? How is persona defined?
4. Apply to your agent brief

### Study Patterns

**For Agent Design:**
- Read Cursor, Cline, Devin, Replit -- these are all agent/coding tools with excellent constraint frameworks
- Look for: hard boundaries, tool descriptions, error handling, self-limitation patterns

**For Model Behavior:**
- Read Anthropic (Claude variants), OpenAI, XAI (Grok) -- understand how large model providers define behavior
- Look for: tone/voice guidance, reasoning style, capability boundaries, edge case handling

**For Specialized Tasks:**
- Google Gemini: multimodal reasoning
- Hume: emotional intelligence and voice
- Meta Llama: open-source instruction patterns

## Key Learnings (Patterns Observed)

- **Clarity and Specificity:** Instructions must be unambiguous. Bad: "be helpful". Good: "respond in under 3 sentences, cite sources"
- **Tool Definitions:** Each tool needs clear inputs, outputs, side effects, and error handling
- **Behavioral Guardrails:** Explicitly state what the agent *cannot* do, not just what it can
- **Persona + Constraint Pairing:** Persona defines voice; constraints define boundaries. Both required
- **Self-Limitation:** The best prompts teach agents when NOT to act, not just what to do
- **Context Boundaries:** Successful prompts define scope: what data the agent can access, what it cannot touch

## Next Steps

1. **Immediate:** Browse `references/{MODEL_NAME}/` for a pattern you need
2. **Short-term:** Extract 3-5 specific patterns and document in your agent brief
3. **Medium-term:** Update SOUL.md and all CHANNEL_BOOTSTRAP.md files with adopted patterns
4. **Long-term:** Use this as ongoing reference as you refine agent prompts

## See Also
- [[AGENTS.md#Agent Brief Completeness Doctrine]] -- how to structure agent briefs
- [[SOUL.md]] -- example of comprehensive agent prompt
- [[WORKSPACE_PHILOSOPHY.md]] -- governance framework
- [[skills/agent-router/SKILL.md]] -- agent discovery and routing
