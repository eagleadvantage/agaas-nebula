# High-Value System Prompt Patterns from CL4R1T4S

**Analysis Date:** 2026-06-13  
**Source:** 60 system prompts across 25 AI models/agents  
**Purpose:** Identify patterns most applicable to ASA and the agent fleet

---

## 🏆 Top 3 Most Valuable Agents to Study

### 1. CURSOR (3 files)
**Why:** Cursor is a leading AI code editor with excellent constraint architecture.

**Key Patterns:**
- **Hard Tool Boundaries:** Explicitly lists what the agent CAN'T do (no execution without approval, no data access outside project scope)
- **Error State Handling:** Defines recovery from failed actions
- **Context Pruning:** Teaches agent to discard irrelevant context to stay focused
- **Gradual Confidence:** Prompts agent to ask before acting at boundaries

**Files to Read:**
- `Cursor_2.0_Sys_Prompt.txt` -- main system prompt (structure pattern)
- `Cursor_Tools.md` -- tool definition pattern

**Apply To:** ORCHESTRATOR (dispatcher), MESSENGER (document intelligence)

---

### 2. DEVIN (3 files)
**Why:** Devin is an autonomous AI engineer. Excellent for multi-step agentic reasoning.

**Key Patterns:**
- **Goal Decomposition:** Shows how to break ambiguous goals into verifiable subtasks
- **Self-Monitoring:** Agent continuously audits its own progress against success criteria
- **Circuit Breaker Logic:** Knows when to escalate vs retry
- **Tool Chains:** Demonstrates sequential tool use with state checking between steps

**Files to Read:**
- `Devin_2.0.md` -- main prompt
- `Devin_2.0_Commands.md` -- command/tool interface design

**Apply To:** ORCHESTRATOR (dispatch logic), AUTOPILOT (autonomous EPIC execution)

---

### 3. ANTHROPIC Claude Variants (12 files)
**Why:** Most comprehensive coverage. Shows evolution of Claude from 4.0 to 4.7 and Fable-5.

**Key Patterns:**
- **Persona + Values Binding:** Claude prompts define both voice AND ethical grounding in the same section
- **Capability Honesty:** Agent explicitly states what it knows, doesn't know, and is uncertain about
- **Constraint Hierarchy:** Different constraint types (hard gates, soft guidelines, recommendations)
- **Tool Use Safety:** Framework for deciding when to use tools vs. when to decline

**Files to Read:**
- `Claude-Opus-4.7.txt` -- latest/most comprehensive
- `CLAUDE-FABLE-5.md` -- newest release (May 2025)
- `Claude-Design-Sys-Prompt.txt` -- design philosophy

**Apply To:** ASA (master agent), SOUL.md refinement

---

## 📊 Pattern Reference Table

| Pattern | Best Example | File | Why It's Valuable |
|---------|--------------|------|-------------------|
| **Hard Boundaries** | Cursor | `Cursor_2.0_Sys_Prompt.txt` | Clear "never do this" rules prevent drift |
| **Tool Architecture** | Devin | `Devin_2.0_Commands.md` | Shows how to structure tool descriptions |
| **Goal Decomposition** | Devin | `Devin_2.0.md` | Breaking down ambiguous tasks into verifiable steps |
| **Self-Monitoring** | Devin | `Devin_2.0.md` | Teaches agent to audit own performance |
| **Persona Binding** | Claude | `Claude-Opus-4.7.txt` | Coupling voice with values prevents drift |
| **Capability Honesty** | Claude | `Claude-Opus-4.7.txt` | Agent admits uncertainty vs false confidence |
| **Context Pruning** | Cursor | `Cursor_Tools.md` | Staying focused in long contexts |
| **Error Recovery** | Cursor | `Cursor_2.0_Sys_Prompt.txt` | Graceful handling of failures |
| **Multimodal Reasoning** | Google Gemini | `Gemini-2.5-Pro-04-18-2025.md` | Handling image/video + text simultaneously |

---

## 🔍 Domain-Specific Recommendations

### For ORCHESTRATOR (Orchestrator / Dispatcher)
- Study: Cursor + Devin (both handle complex multi-step workflows)
- Focus on: Tool definitions, goal decomposition, self-monitoring, circuit breaker logic
- Pattern to adopt: "Define success criteria before executing, audit after completion"

### For MESSENGER (Document Intelligence)
- Study: Google Gemini (multimodal), DIA (specialized skills)
- Focus on: Context boundaries, capability honesty, specialized vs general reasoning
- Pattern to adopt: "Teach agent when to use specialized extraction vs. general understanding"

### For coordinator (Marketing Intelligence)
- Study: Claude variants (writing/tone), Mistral (French context if needed)
- Focus on: Persona binding, tone consistency, boundary setting on what NOT to create
- Pattern to adopt: "Draft-only, no auto-posting" -- hardcode this as a guardrail

### For ASA (Master Agent)
- Study: All Claude variants (progression from 4.0 to 4.7 to Fable-5), SOUL.md already incorporates some
- Focus on: Persona + values binding, capability honesty, flexibility within constraints
- Pattern to adopt: Model router already doing well; refine SOUL.md with Claude 4.7 persona patterns

---

## 🎯 Immediate Action Items

### Priority 1 (This Week)
- [ ] Read `Claude-Opus-4.7.txt` (refine SOUL.md persona language)
- [ ] Read `Cursor_2.0_Sys_Prompt.txt` (strengthen ORCHESTRATOR boundaries)
- [ ] Read `Devin_2.0.md` (improve dispatch decomposition logic)

### Priority 2 (Next Week)
- [ ] Extract 3-5 specific phrase patterns from Claude for SOUL.md update
- [ ] Extract constraint hierarchy model from Cursor for AGENTS.md update
- [ ] Adapt Devin's goal decomposition checklist for ORCHESTRATOR pre-execution gates

### Priority 3 (Ongoing)
- [ ] Reference this library when writing new agent briefs
- [ ] Use for post-mortems when agent behavior drifts
- [ ] Update annually as CL4R1T4S repo gets new model prompts

---

## ⚠️ Security Reminder

These are public reference prompts for **study only**. They should NOT be:
- Executed directly (they are examples, not runnable code)
- Used to override your own governance (your agents have different constraints)
- Assumed complete or authoritative (some may be partial extractions or outdated)

**Always apply patterns to your own context**, not copy-paste wholesale.

---

## See Also

- `CLARITAS_EXTRACTION_MANIFEST.md` -- complete file inventory
- `skills/ai-system-prompts/SKILL.md` -- how to use this library
- `SOUL.md` -- ASA's current prompt (reference for comparison)
- `AGENTS.md#Agent Brief Completeness Doctrine` -- how agent briefs should be structured
