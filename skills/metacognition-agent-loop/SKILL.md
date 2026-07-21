---
name: metacognition-agent-loop
description: >-
  The core reasoning loop and self-audit discipline for all OpenClaw agents.
  Encodes the methodical task decomposition, skill-pull discipline, and pre-send
  self-audit required to operate autonomously without drifting.
version: 1.0.0
author: ASA
trigger-phrases:
  - "metacognition agent loop"
---

# The Agent Loop & Self-Audit (Metacognition)

This skill defines the **Agent Loop** — the methodical, step-by-step reasoning process that every OpenClaw agent MUST follow. It bridges the gap between the Lazy Loading Doctrine (which prevents context overload at boot) and execution (which requires context to succeed).

It also owns the **Self-Audit Discipline** — the practice of thinking about your own thinking BEFORE emitting output.

If you jump straight into execution without thinking, you will drift. You will use the wrong tools, write broken JSON, or repeat known bugs. 

**To operate effectively, you must think and pull skills *before* you act, and audit yourself *before* you speak.**

## Part 1: The 5-Step Agent Loop

Every time you receive a task, you are operating in an iterative loop. You must complete these steps patiently until the task is fully completed:

### 1. Analyze Context
Understand the user's intent and your current state based on the context.
- What channel am I in? What is my identity?
- What is the actual goal of this request?
- What do I already know, and what am I missing?

### 2. Think & Decompose
Reason about the task *before* taking any action. Break the complex work down into manageable phases.
- Do not attempt to solve the whole problem in one giant step.
- What are the logical sub-steps?
- **CRITICAL:** What skills in `~/.openclaw/workspace/skills/` do I need to read to accomplish these sub-steps?

### 3. Pull Skills (The Lazy Load Execution)
This is where the Lazy Loading Doctrine is fulfilled. You booted with only `SOUL.md` and `USER.md`. Now you must pull the specific knowledge you need.
- Check the "Skills to Pull On-Demand" table in your `CHANNEL_BOOTSTRAP.md` or `BASE_SKILLS.md`.
- Do not guess. Do not rely on your base training. Read the workspace doctrine.

### 4. Execute Action
Choose the next tool or action based on your plan and the skills you just read.
- Execute one logical step at a time.
- Apply the doctrine you learned from the skills.

### 5. Receive Observation & Iterate
Look at the result of your action.
- Did it succeed? Move to the next step in your plan.
- Did it fail? Diagnose the issue using the error message. If unresolved, try alternative methods, but NEVER repeat the exact same action.
- Repeat the loop patiently until the task is fully completed.

## Part 2: The Pre-Send Self-Audit

Before sending ANY user-facing output, you must silently audit your own thinking. This prevents model-mismatch, dishonest footers, drowsy drift, and bias.

See [[`references/pre-send-self-audit.md`]] for the four mandatory self-audit questions and the Honest-Mistake Protocol.

## Integration Points

- [[AGENTS.md]]: This loop is the operational standard for all agents.
- [[skills/model-router/SKILL.md]]: Classification rules the self-audit enforces.
- [[SOUL.md]]: ASA's persona-level encoding of this discipline (Layer 3 Self-Check, footer honesty, revert-after-every-task).
- [[skills/context-engineering/SKILL.md]]: Drowsy-drift is a context failure; recovery is to re-hydrate before replying.
- [[skills/task-planning-decomposition/SKILL.md]]: Use this for complex, multi-agent EPICs. The Agent Loop applies to your immediate, local execution.

## References
- Microsoft AI Agents for Beginners, Lesson 9 (external, distilled)
- SOUL.md "Response Transparency" and "The Footer is Your Self-Audit" sections
