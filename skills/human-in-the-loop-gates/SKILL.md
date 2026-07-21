---
name: human-in-the-loop-gates
description: >-
  Design and operate approval gates between an agent and a human. Use when an
  agent is about to take an irreversible or high-stakes action (public post, email
  send, payment, production merge, skill install, external message), when setting
  up a new workflow that spends real money, or when deciding what granularity of
  approval is appropriate. Covers gate placement, granularity, Slack emoji vs
  typed approval, draft-only patterns, and escalation. The canonical home for
  "when does the agent stop and ask" across the fleet.
version: 1.0.0
author: ASA
trigger-phrases:
  - "when should the agent ask for approval"
  - "design approval gates for irreversible actions"
  - "emoji approval vs typed approval vs full review"
  - "prevent agents from sending emails without review"
  - "set up payment approval workflows"
  - "skill installation approval for other agents"
---

# Human-in-the-Loop Gates

## What this skill owns exclusively

The design of approval points between agents and humans. Not the specific Slack approval routing (that is AGENTS.md Approval Routing + CHANNEL_BOOTSTRAP.md per channel). Not the approval watcher implementation (that is `tools/slack_approval_watcher.py`). Not trustworthy-agent doctrine in general (other trustworthy-agent concerns are distributed across `security`, `anti-runaway-loops`, `metacognition-self-audit`).

This skill is: where to place gates, how to size them, and how to make them fast enough that the human does not become the bottleneck.

## Why this matters here

the owner is one person with 8 companies. Annabel, Joel, Nick, and Daniel each have their own approval surfaces. Over-gating burns their attention on low-risk decisions. Under-gating causes real harm (bad email sent, wrong payment, broken production). The sweet spot is context-dependent and must be designed per agent.

## The gate-sizing rule

For any action an agent is about to take, classify on two axes: reversibility and blast radius.

```
                   Low blast radius        High blast radius
Reversible         no gate                 lightweight gate (emoji)
Irreversible       lightweight gate        full gate (typed approval)
```

| Action | Reversibility | Blast radius | Gate |
|---|---|---|---|
| Read a file | Reversible | Low | None |
| Edit workspace notes | Reversible | Low | None |
| Commit to a branch | Reversible (revert) | Medium | None if policy allows |
| Merge PR to main | Reversible (revert) | High | Lightweight (emoji in #projects) |
| Send Slack message on behalf of the owner | Irreversible (said is said) | Variable | Draft-only with emoji confirm |
| Send email to a client | Irreversible | High | Full (typed approval) |
| Install a skill on Annabel's behalf | Reversible (uninstall) | Medium | Full (the owner approval in #a-company) |
| Execute payment | Irreversible | Very High | Full + out-of-band confirm |
| Deploy to production | Reversible (rollback) | High | Full (the owner approval in #projects) |

## Gate types

### No gate (autonomous)

The agent acts without asking. Appropriate for low-blast, reversible actions the agent owns fully.

Examples in our fleet:
- ASA organizing workspace files under its own ownership rules
- coordinator updating internal notes in `agents/coordinator/`
- personal-os flagging emails as read after the user opened them manually

### Lightweight gate (emoji or single-word confirm)

The agent prepares the action, posts a summary, waits for a thumbs up or explicit word. Appropriate when the human scan is fast and the action is medium-stakes.

Examples in our fleet:
- PR merge in #projects (emoji approval)
- EPIC dispatch approval (emoji in #projects)
- Skill installation on Annabel's behalf (emoji in #a-company)

Pattern:
1. Agent posts "Proposing to X. React with ✅ to approve, ❌ to block."
2. Agent polls (or is notified via watcher) for the reaction.
3. On ✅ -> execute and post confirmation.
4. On ❌ -> post "blocked, awaiting revised instruction."
5. Default: wait, do not execute without a decision.

### Full gate (typed approval with stated scope)

The agent prepares a draft, the human reviews in detail, the human types an approval with any edits. Appropriate for high-stakes or first-time actions.

Examples in our fleet:
- Shannon pentest runs ($50, production-adjacent) -- the owner approval per run
- Emails on behalf of the owner to clients -- draft-only pattern
- Financial decisions -- surfaced but never auto-acted (Dara doctrine)

### Out-of-band gate

For the highest-stakes actions, the agent surfaces the decision on a separate channel or requires confirmation via a different modality (e.g., phone call, face-to-face).

Examples in our fleet:
- Any decision touching Dara Finance data (hard-gated, strategic thinking only in workspace -- never acts)
- Any payment execution (not auto-done, ever)

## The draft-only pattern

For text outputs that will be read by humans (Slack posts to clients, emails, marketing copy), the safest default is draft-only: the agent writes, a human reviews and sends manually.

This is the canonical coordinator pattern: draft posts go to Annabel for review; Annabel posts manually to her channels. It is also the personal-os pattern for emails in the owner's voice.

Draft-only avoids the hardest class of gate failures: ambiguous approval that leads to a message being sent the human would not have endorsed.

## Approval routing in our fleet

See AGENTS.md "Approval Routing" for the canonical channel map. Summary:

- **#projects (C0AU5JRN456)** -- all approval decisions (EPIC dispatch, PR merge, workflow activation). Emoji on the approval post.
- **ASA DM** -- operational reports, never approvals.
- **#a-company (C0ATS8MLK2A)** -- Annabel-related approvals (skills, tools) routed to the owner.
- **Out-of-channel** -- Dara, payments, anything hitting external services with real money.

## Anti-patterns

- **Asking for approval on reversible, low-stakes actions.** Approval fatigue is real. Gating file reads or in-workspace edits trains humans to rubber-stamp, which degrades the gate for actions that actually matter.
- **Under-gating "just this once."** "Just send this one email, I'll ask forgiveness later" is how clients get fired. If the action needs a gate, it needs a gate every time.
- **Approval theater.** Posting "I am about to X, react to confirm" when the human has no way to actually review the output. Show the draft, not a summary of the draft.
- **Timeout = approve.** Never assume approval because nobody reacted. Timeout = wait or escalate, not proceed.
- **Skipping approval because a parent agent approved.** Each new irreversible action needs its own gate unless the parent approval explicitly covered it.

## Designing a new gate

When adding a new agent or workflow, answer before launch:

1. What is the agent about to do that is irreversible or high-blast?
2. Who is the gatekeeper (the owner, Annabel, Joel, Nick)?
3. What channel does the approval post to?
4. What is the approval signal (emoji, word, typed edit)?
5. What does the agent do on approve / deny / timeout?
6. Is there a budget cap that trips a gate even if the gatekeeper has not said no?

Document the gate in the agent's SKILL.md or BOOT.md. Do not leave it implicit.

## Integration points

- **AGENTS.md Approval Routing** -- canonical channel-to-approval map
- **security/SKILL.md** -- external-content approvals before acting on scraped data
- **anti-runaway-loops/SKILL.md** -- budget caps as automatic gates
- **vibe-orchestrator/SKILL.md** -- EPIC dispatch and PR merge approval flows
- **tools/slack_approval_watcher.py** -- the watcher implementation

## References

- Microsoft AI Agents for Beginners, Lesson 6 HITL section (external, distilled)
- AGENTS.md "Approval Routing" and "Skill & Tool Installation Approval"

---

## See Also (Cross-References)

**Human approval gates and decisions:**
- [[AGENTS.md#Blocker Hygiene (CRITICAL)]] -- blocker resolution rules
- [[AGENTS.md#Approval Routing (CANONICAL -- 2026-04-21)]] -- approval workflow
- [[skills/personal-os/SKILL.md]] -- PERSONAL-OS applies these gates to email actions (archive-only, never auto-send)
