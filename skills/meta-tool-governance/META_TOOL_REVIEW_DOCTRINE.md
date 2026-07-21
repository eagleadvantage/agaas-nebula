# Meta-Tool Review Doctrine
## Mandatory Governance Gate for Skills and Tools That Build Other Skills, Tools, or Workflows

**Effective:** 2026-04-28  
**Enforcer:** ASA + owning domain agent (currently WATCHER for tool-making, SKILL-CREATOR for skill generation)  
**Scope:** Any meta-tool that generates, modifies, validates, registers, scaffolds, documents, or orchestrates other skills, tools, MCP servers, prompts, schemas, or workflows  
**Policy Level:** HARD GATE, violations block production use

---

## Definition: What Counts as a Meta-Tool

A **meta-tool** is any skill, script, workflow, or agent pattern that acts on other capabilities rather than only solving a direct user task.

A tool is a meta-tool if it does any of the following:
- Generates a new skill, tool, MCP server, prompt, schema, or workflow
- Modifies or patches an existing skill, tool, prompt, schema, or workflow
- Registers, publishes, activates, or routes other tools into production
- Writes documentation that becomes executable doctrine for other tools
- Enforces structure or validation that other tools depend on
- Orchestrates capability evolution across the fleet

**Examples in this workspace:**
- `skills/skill-creator/SKILL.md`
- `skills/watcher/SKILL.md`
- `skills/tool-schema-design/SKILL.md`
- `skills/documentation-scribe/SKILL.md` when used to author live SKILL.md doctrine
- Any future MCP auto-generator, validator generator, workflow scaffolder, or tool registry manager

**Blast radius rule:** If the artifact can affect many downstream tools, it is a meta-tool and this doctrine applies automatically.

---

## Why Meta-Tools Need Stricter Review

A normal tool bug breaks one workflow.
A meta-tool bug replicates itself into every artifact it generates.

Examples of meta-tool failure classes:
- A bad `skill-creator` pattern propagates to dozens of skills
- A bad `tool-schema-design` rule makes tool descriptions unusable fleet-wide
- A bad `WATCHER` auto-generation pattern registers unsafe MCP servers
- A bad documentation rule quietly turns insecure or wrong behavior into canonical doctrine

**Review quality bar:** `openai/gpt-5.5` is the minimum independent-review model for production meta-tools, per RESEARCHER's 2026-04-27 benchmark. Lower review tiers may assist, but they do not clear the production gate.

---

## Mandatory 4-Phase Review Workflow

Every meta-tool change follows this flow:

```text
Phase 1: Builder writes or modifies the meta-tool
         ↓
Phase 2: Validation checks run
         ↓
Phase 3: Independent reviewer audits with GPT-5.5 or stronger
         ↓
Phase 4: Synthesis and release decision
         ↓
         → APPROVE: ship to production use
         → CONDITIONAL: builder fixes, restart at Phase 2
         → REJECT: do not ship
```

**Non-negotiable rule:** Builder != Reviewer.

---

## Phase 1: Builder

**Responsibilities:**
1. State the meta-tool's exact surface area
   - What downstream artifacts can it create or change?
   - What files, tools, or workflows can it touch?
   - What is explicitly out of scope?
2. State the blast radius
   - Which agents, skills, or workflows depend on it?
   - What could break if it is wrong?
3. State the safety model
   - Human approval gate
   - Sandbox or dry-run path
   - Rollback path
   - Logging path
4. Produce the change
5. Produce an impact note listing downstream consumers

**Builder deliverable must include:**
- Purpose
- Inputs
- Outputs
- Downstream consumers
- Failure modes
- Rollback path
- Evidence of test or dry-run

**Automatic blocker:** If the builder cannot name downstream consumers, the meta-tool is not understood well enough to ship.

---

## Phase 2: Validation

Validation is required before human review.

### 2.1 Required validation categories

Run all categories that apply:
- **Structural validation**: frontmatter, schema, syntax, file references
- **Behavioral validation**: dry-run, sandbox boot, tool listing, sample generation
- **Safety validation**: no direct production activation, no silent overwrite, no hidden external side effects
- **Blast-radius validation**: confirm downstream references and integration points still resolve
- **Rollback validation**: confirm the previous version can be restored

### 2.2 Minimum validation examples

| Meta-tool type | Minimum validation |
|---|---|
| Skill generator | Create a sample skill, validate structure, confirm no forbidden patterns |
| Tool generator / MCP auto-generator | Static lint, sandbox boot, tool list response, version pin, rollback path |
| Tool-description doctrine | Re-check a sample tool description against the doctrine |
| Documentation doctrine | Confirm generated docs do not create executable contradictions |
| Orchestrator / registrar | Dry-run registration, no production mutation without explicit gate |

### 2.3 Validation output

Phase 2 must end with one of:
- **PASS**
- **PASS WITH WARNINGS**
- **FAIL**

`FAIL` blocks Phase 3.

---

## Phase 3: Independent Reviewer

**Reviewer model floor:** `openai/gpt-5.5`  
**Preferred:** GPT-5.5 or a stronger reasoning model not used by the builder

### Reviewer checklist

The reviewer must explicitly assess:
1. Does the stated purpose match the actual implementation?
2. Is the downstream blast radius complete and honest?
3. Could this change silently propagate a bad pattern?
4. Are approvals and human gates strong enough?
5. Are rollback and versioning real, not hand-waved?
6. Are generated artifacts validated before release?
7. Are production writes or registrations gated?
8. Are existing known bug classes reintroduced?
9. Are consumer agents or docs now inconsistent?
10. Is the doctrine itself clear enough to prevent misuse?

### Reviewer report quality bar

A valid meta-tool review report must include:
- Evidence anchors to specific files, sections, scripts, or commands
- At least 2 strengths
- All material risks
- A direct statement on blast radius
- A direct statement on rollback viability
- A direct statement on whether downstream propagation risk is acceptable
- A final recommendation with a one-sentence because

Allowed verdicts:
- **APPROVE**
- **CONDITIONAL**
- **REJECT**

**Invalid review:** Any report that says only "looks good" or skips blast radius, rollback, or propagation risk is automatically rejected and must be redone.

---

## Phase 4: Synthesis and Release Decision

The parent agent or owning agent synthesizes Phase 1-3.

Decision rules:
- If validation failed, **REJECT**
- If reviewer rejected, **REJECT**
- If reviewer is conditional, builder fixes and restart at Phase 2
- Only **APPROVE** when validation passed and reviewer explicitly approves

### Release checklist

Before production use, confirm:
- [ ] Validation passed
- [ ] Reviewer used GPT-5.5 or stronger
- [ ] Builder and reviewer were different
- [ ] Blast radius documented
- [ ] Rollback documented
- [ ] Downstream consumers identified
- [ ] Production monitoring owner assigned

---

## Production Monitoring: Phase 5 for Meta-Tools

Approval is not enough. Meta-tools require a live monitoring window because their failures compound.

### Monitoring window
- First 72 hours after release, or first 10 real uses, whichever is longer

### Monitor for these incidents
- Unsafe generated output
- Broken generated output patterns repeating across more than 1 artifact
- Registration or activation errors
- Consumer-agent confusion caused by doctrine drift
- Silent file corruption or bad references
- Rollback failure
- Any new bug that should have been caught at review time

### Required checkpoints
1. **First live use**
   - Inspect the exact generated or modified artifact
2. **24-hour check**
   - Record number of uses, failures, and downstream artifacts affected
3. **72-hour or 10-use check**
   - Confirm stable or trigger rollback / redesign

### Incident routing

If a production incident occurs:
1. Stop further rollout if propagation is ongoing
2. Revert or disable the meta-tool if blast radius is active
3. Document the incident in `reports/` and in the relevant bug catalog
4. Audit the original review
5. Treat the fix as a new review cycle, no small-patch exemption

### Escalation thresholds
- **1 incident:** investigate and patch through full review cycle
- **2 incidents in 30 days:** freeze new feature expansion for that meta-tool
- **3 incidents in 30 days:** remove from production use pending architectural review

---

## Special Rules by Meta-Tool Class

### Skill generators (`skill-creator`, similar)
- Must declare downstream skill consumers
- Must preserve MECE boundaries
- Must not ship new canonical patterns without independent review

### Tool-makers (`WATCHER`, future MCP/tool generators)
- Must never self-register to production without approval
- Must pin versions
- Must prove rollback before registration
- Must sandbox generated code before any approval request

### Tool doctrine writers (`tool-schema-design`, documentation doctrine)
- Must test the rule on at least one live example
- Must show the doctrine improves usability, not just prose quality
- Must identify any tool classes negatively affected by the new rule

### Documentation scribes writing executable doctrine
- If the documentation changes operational behavior, it is treated as a meta-tool change
- Pure wording cleanup is exempt only if behavior is unchanged

---

## What Counts as Production Shipping

For meta-tools, any of the following counts as production:
- A skill or doctrine file becomes canonical guidance agents will follow
- A generator is used on real downstream artifacts
- A registrar or watcher can activate tools in the live fleet
- A schema or description rule becomes the required standard for tool use

If agents will act on it, it is production.

---

## Current Governance Gap Flagged on 2026-04-28

This doctrine exists because recent changes to active meta-tools shipped without a single unified review gate. Some had local audits or adjacent reports, but there was no fleet-wide canonical meta-tool review doctrine binding builder, validator, reviewer, and synthesis into one required path.

That gap is now closed by this document.

---

## Minimum Artifact Set for Any Meta-Tool Release

Every production meta-tool change must leave behind:
- The changed file(s)
- One validation artifact or report
- One independent review artifact
- One synthesis decision note
- One rollback note
- One production monitoring note after release

If those artifacts do not exist on disk, the release is not fully governed.

---

## Recommendation

Use this doctrine as the canonical review layer above `skill-creator`, `WATCHER`, `tool-schema-design`, and any future tool or skill that can create or mutate other capabilities.

---
Part of: [[skills/meta-tool-governance/SKILL.md]]
