## Skill Creation Process

Skill creation involves these steps:

1. Understand the skill with concrete examples
2. Plan reusable skill contents (scripts, references, assets)
3. Initialize the skill (run init_skill.py)
4. Edit the skill (implement resources and write SKILL.md)

### Step 4.5: Meta-Tool Governance + n8n MCP-First Validation (CONDITIONAL HARD GATE)

Run this step whenever the skill is a **meta-tool** or the skill touches **n8n**.

#### 4.5a Meta-tool governance gate

A skill is a meta-tool when its description or body indicates that it **generates, creates, auto-generates, registers, scaffolds, documents doctrine for, or orchestrates** other skills, tools, MCP servers, prompts, schemas, or workflows.

**If the skill is a meta-tool:**
- [[`META_TOOL_REVIEW.md`]] is mandatory in the skill root before packaging.
- The review is not optional documentation. It is the artifact proving the required governance pass happened.
- Meta-tools require the mandatory **Phase 3 independent review gate** before release.
- Canonical policy: [[`skills/meta-tool-governance/META_TOOL_REVIEW_DOCTRINE.md`]]

**Validator:**

```bash
python3 skills/skill-creator/scripts/quick_validate.py --meta-tool-check <path-to-skill>
```

Exit codes:
- 0 = meta-tool and [[`META_TOOL_REVIEW.md`]] present
- 1 = meta-tool but [[`META_TOOL_REVIEW.md`]] missing, packaging blocked
- 2 = not a meta-tool

#### 4.5b n8n MCP-first gate

**This step also runs when the skill touches n8n.** Detection: the skill's name, description, trigger-phrases, `owns` section, scripts, or references contain any of: `n8n`, `n8n__`, `n8n-workflow-sdk`, `localhost:5678`, `/api/v1/workflows`, `/rest/workflows`. If none of these are present, skip the n8n portion.

When the n8n gate is active, the generated skill MUST use the n8n MCP server for any workflow mutation. This is the operational enforcement of [[`skills/n8n/SKILL.md`]] -> Canonical Rules -> Rule 1:

> "Use the n8n MCP server for workflow creation and modification. Do not use raw REST workflow JSON mutation when MCP is the supported path."

#### What's blocked

- Direct HTTP calls to workflow endpoints instead of MCP tools
- Manual export-edit-import cycles (always use n8n__get_workflow_details + n8n__update_workflow)
- Instructions to manually edit workflow JSON in the UI (always use programmatic MCP flows)
- SDK-composed workflows without an accompanying MCP deploy / validate call (warn first, block on second pass)

#### What's allowed

- All MCP tools: `n8n__create_workflow_from_code`, `n8n__update_workflow`, `n8n__validate_workflow`, `n8n__get_workflow_details`, `n8n__publish_workflow`, etc.
- Webhook triggers via `curl` to `/webhook/<path>`
- Health checks (`/healthz`, `/rest/login` for liveness)
- Read-only inspection fetches (GET only, with an inspection-only comment)
- Documentation of REST as a fallback in [[`references/rest-api-fallback.md`]] if it carries the canonical disclaimer paragraph (see policy doc)

#### How to run the n8n validator

```bash
python3 skills/skill-creator/scripts/validate_n8n_mcp_first.py <path-to-skill>
```

Exit codes:
- 0 = PASS (or no n8n touch detected; validator was a no-op)
- 1 = BLOCK (cannot proceed to packaging; rewrite required)
- 2 = WARN (proceed, but add to impact audit report)

#### Rewrite loop

If either validator blocks, it returns a structured rewrite instruction citing the violated rule. The generator (skill-creator) gets ONE rewrite attempt. If the second pass still blocks, escalate to the human reviewer with the violation report at `reports/skill-audits/{skill-name}-validation-violations-{YYYY-MM-DD}.md`.

#### Reference

- Meta-tool governance: [[`skills/meta-tool-governance/META_TOOL_REVIEW_DOCTRINE.md`]]
- n8n policy: [[`reports/n8n-mcp-enforcement-policy.md`]]
- Underlying n8n rule: [[`skills/n8n/SKILL.md`]] -> Canonical Rules -> Rule 1

5. **Impact Audit & Fleet Integration Gate (MANDATORY)** -- update every fleet agent that depends on the skill
6. Package the skill (run package_skill.py)
7. Iterate based on real usage

Follow these steps in order, skipping only if there is a clear reason why they are not applicable. Step 5 is a HARD GATE: a skill is NOT "done" until the impact audit is complete and impacted agents have been updated.

**Update Task-to-Skill Mappings (MANDATORY):** If the new skill is one that agents should pull on-demand before executing certain tasks, you MUST add it to the appropriate mapping table.
- If it applies to all agents (e.g., a new coding standard), add it to `skills/skill-index/BASE_SKILLS.md`.
- If it applies only to specific agents, add it to their respective `CHANNEL_BOOTSTRAP.md` files under the "Domain-Specific Skills" table.

### Skill Naming

- Use lowercase letters, digits, and hyphens only; normalize user-provided titles to hyphen-case (e.g., "Plan Mode" -> `plan-mode`).
- When generating names, generate a name under 64 characters (letters, digits, hyphens).
- Prefer short, verb-led phrases that describe the action.
- Namespace by tool when it improves clarity or triggering (e.g., `gh-address-comments`, `linear-address-issue`).
- Name the skill folder exactly after the skill name.

### Step 1: Understanding the Skill with Concrete Examples

Skip this step only when the skill's usage patterns are already clearly understood. It remains valuable even when working with an existing skill.

To create an effective skill, clearly understand concrete examples of how the skill will be used. This understanding can come from either direct user examples or generated examples that are validated with user feedback.

For example, when building an image-editor skill, relevant questions include:

- "What functionality should the image-editor skill support? Editing, rotating, anything else?"
- "Can you give some examples of how this skill would be used?"
- "I can imagine users asking for things like 'Remove the red-eye from this image' or 'Rotate this image'. Are there other ways you imagine this skill being used?"
- "What would a user say that should trigger this skill?"

To avoid overwhelming users, avoid asking too many questions in a single message. Start with the most important questions and follow up as needed for better effectiveness.

Conclude this step when there is a clear sense of the functionality the skill should support.

### Step 2: Planning the Reusable Skill Contents

To turn concrete examples into an effective skill, analyze each example by:

1. Considering how to execute on the example from scratch
2. Identifying what scripts, references, and assets would be helpful when executing these workflows repeatedly

Example: When building a `pdf-editor` skill to handle queries like "Help me rotate this PDF," the analysis shows:

1. Rotating a PDF requires re-writing the same code each time
2. A `scripts/rotate_pdf.py` script would be helpful to store in the skill

Example: When designing a `frontend-webapp-builder` skill for queries like "Build me a todo app" or "Build me a dashboard to track my steps," the analysis shows:

1. Writing a frontend webapp requires the same boilerplate HTML/React each time
2. An `assets/hello-world/` template containing the boilerplate HTML/React project files would be helpful to store in the skill

Example: When building a `big-query` skill to handle queries like "How many users have logged in today?" the analysis shows:

1. Querying BigQuery requires re-discovering the table schemas and relationships each time
2. A [[`references/schema.md`]] file documenting the table schemas would be helpful to store in the skill

To establish the skill's contents, analyze each concrete example to create a list of the reusable resources to include: scripts, references, and assets.

### Step 3: Initializing the Skill

At this point, it is time to actually create the skill.

Skip this step only if the skill being developed already exists, and iteration or packaging is needed. In this case, continue to the next step.

When creating a new skill from scratch, always run the `init_skill.py` script. The script conveniently generates a new template skill directory that automatically includes everything a skill requires, making the skill creation process much more efficient and reliable.

Usage:

```bash
scripts/init_skill.py <skill-name> --path <output-directory> [--resources scripts,references,assets] [--examples]
```

Examples:

```bash
scripts/init_skill.py my-skill --path skills/public
scripts/init_skill.py my-skill --path skills/public --resources scripts,references
scripts/init_skill.py my-skill --path skills/public --resources scripts --examples
```

The script:

- Creates the skill directory at the specified path
- Generates a SKILL.md template with proper frontmatter and TODO placeholders
- Optionally creates resource directories based on `--resources`
- Optionally adds example files when `--examples` is set

After initialization, customize the SKILL.md and add resources as needed. If you used `--examples`, replace or delete placeholder files.

### Step 4: Edit the Skill

When editing the (newly-generated or existing) skill, remember that the skill is being created for another instance of Codex to use. Include information that would be beneficial and non-obvious to Codex. Consider what procedural knowledge, domain-specific details, or reusable assets would help another Codex instance execute these tasks more effectively.

#### Learn Proven Design Patterns

Consult these helpful guides based on your skill's needs:

- **MECE discipline (MANDATORY before creating or editing any skill)**: See references/mece-principle.md for the Mutually Exclusive, Collectively Exhaustive principle. Read this BEFORE adding a section to any existing skill or creating a new one. It is the single strongest defense against duplication and gaps in the skill library.
- **Multi-step processes**: See references/workflows.md for sequential workflows and conditional logic
- **Specific output formats or quality standards**: See references/output-patterns.md for template and example patterns

These files contain established best practices for effective skill design.

#### Start with Reusable Skill Contents

To begin implementation, start with the reusable resources identified above: `scripts/`, `references/`, and `assets/` files. Note that this step may require user input. For example, when implementing a `brand-guidelines` skill, the user may need to provide brand assets or templates to store in `assets/`, or documentation to store in `references/`.

Added scripts must be tested by actually running them to ensure there are no bugs and that the output matches what is expected. If there are many similar scripts, only a representative sample needs to be tested to ensure confidence that they all work while balancing time to completion.

If you used `--examples`, delete any placeholder files that are not needed for the skill. Only create resource directories that are actually required.

#### Update SKILL.md

**Writing Guidelines:** Always use imperative/infinitive form.

##### Frontmatter

Write the YAML frontmatter with `name` and `description`:

- `name`: The skill name
- `description`: This is the primary triggering mechanism for your skill, and helps Codex understand when to use the skill.
  - Include both what the Skill does and specific triggers/contexts for when to use it.
  - Include all "when to use" information here - Not in the body. The body is only loaded after triggering, so "When to Use This Skill" sections in the body are not helpful to Codex.
  - Example description for a `docx` skill: "Comprehensive document creation, editing, and analysis with support for tracked changes, comments, formatting preservation, and text extraction. Use when Codex needs to work with professional documents (.docx files) for: (1) Creating new documents, (2) Modifying or editing content, (3) Working with tracked changes, (4) Adding comments, or any other document tasks"

Do not include any other fields in YAML frontmatter.

##### Body

Write instructions for using the skill and its bundled resources.

### Step 5: Impact Audit & Fleet Integration Gate (Mandatory)

**HARD GATE -- non-negotiable.** A new or materially-changed skill is NOT "done" until every impacted fleet agent has been updated to reference it. Skip this step ONLY if the skill is provably internal to a single agent and no other agent could ever consume it (rare; document the rationale).

**Rationale:** Fleet agents cannot adopt a skill if they don't know it exists. This gate ensures every new skill updates its consumers. Without this, capabilities land silently and go unused. This gate is the operational enforcement of the AGENTS.md MECE doctrine: agents must know about the skills relevant to their domain, and skills must declare their consumers.

#### 5.1 Identify Impacted Fleet Agents

Before packaging, answer these three questions in writing:

1. **Who will USE this skill?** Read the skill's `owns` / capability section. List every fleet agent whose work the skill directly enables.
2. **Whose workflow CHANGES because this skill exists?** A skill may not be "used" by an agent but may still alter how that agent triages, hands off, or escalates work.
3. **Who needs to KNOW about this capability?** Some agents must be aware of the skill even if they never invoke it (e.g., routers, orchestrators, reviewers).

The combined list (deduped, MECE) is the **impact set**. An empty impact set is a red flag -- re-examine whether the skill is actually needed, or whether you have missed consumers.

#### 5.2 Create the Impact Matrix

Produce a simple table mapping the new skill to every agent in the impact set, with a one-line reason per agent:

```
| Skill              | Agent     | Reason                                              |
|--------------------|-----------|-----------------------------------------------------|
| code-diff-review   | ORCHESTRATOR    | PR review workflow now standardized via this skill  |
| code-diff-review   | AUDITOR   | Optional consult for security-sensitive diffs       |
| code-diff-review   | MECHANIC| Routes diff-review tasks to ORCHESTRATOR -- must be aware |
```

Rules:
- Every row must have a non-empty reason. "Might use it" is not a reason.
- If an agent is intentionally excluded, record it in section 5.5 (skipped agents) with rationale.
- The matrix is part of the skill shipment; it goes into the impact report (see 5.5).

#### 5.3 Update Impacted Agents (HARD GATE -- non-negotiable)

For EVERY agent in the impact matrix, update that agent's [[`SKILL.md`]] (or [[`BOOT.md`]] if the agent uses one) with a reference to the new skill.

**Reference format (use exactly this shape):**

```
See `skills/{new-skill}/SKILL.md` for {capability}.
{One sentence explaining WHY this agent cares -- which capability gap it fills, which workflow it standardizes, or which decision it informs.}
```

**Example:**

```
See [[`skills/code-diff-review/SKILL.md`]] for structured PR review.
ORCHESTRATOR owns PR review and previously hand-rolled diff analysis; this skill standardizes the workflow and reduces variance across reviews.
```

Rules:
- The "WHY" sentence is mandatory. A bare reference without rationale fails the gate.
- Cross-links MUST be bidirectional: the new skill's SKILL.md should also list its consumer agents (in an `owns` / `consumers` section), and each consumer agent's SKILL.md must point back to the new skill.
- Place the reference under the most appropriate existing section in the agent's SKILL.md (e.g., "Skills used", "Workflows", "Tools"). Do NOT create a new top-level section per skill -- that bloats agent docs.
- If an agent's SKILL.md has no natural home for the reference, that is a signal the agent's structure needs work; flag it but still add the reference (under a clearly-marked section).

#### 5.4 Audit Checklist (copy this into your task brief)

Copy this checklist verbatim into the task brief for the new skill. Every box must be checked before proceeding to packaging.

```
New skill impact audit checklist:
- [ ] Skill ownership section clearly defines "owns" and "does_not_own"
- [ ] Identified all fleet agents that depend on this skill (MECE list)
- [ ] Created impact matrix (skill -> [agents]) with a reason per agent
- [ ] Updated SKILL.md (or BOOT.md) for EVERY agent in the matrix
- [ ] Each update explains WHY the agent cares about this skill
- [ ] Cross-links are bidirectional (new skill <-> agent skill)
- [ ] No agent SKILL.md left without integration reference
- [ ] Skipped agents documented with rationale
- [ ] Impact audit documented in `reports/skill-audits/{skill-name}-impact-{YYYY-MM-DD}.md`
```

An unchecked box blocks Step 6 (Packaging). Do not package until all boxes are checked.

#### 5.5 Document the Audit

Write a short impact report and attach it to the final skill shipment.

**Path:** `reports/skill-audits/{skill-name}-impact-{YYYY-MM-DD}.md`

**Required contents:**

1. **Skill purpose** -- one paragraph: what the skill does and who its intended consumers are.
2. **Impact matrix** -- the table from 5.2, copied verbatim.
3. **Update status per agent** -- for each agent in the matrix, record:
   - Agent name
   - File updated (path)
   - Commit / change reference (if available)
   - Status: `updated` | `skipped` (with rationale)
4. **Skipped agents + rationale** -- any agent considered and intentionally excluded, with a one-line reason. "Not relevant" is insufficient; explain why.
5. **Bidirectional cross-link confirmation** -- explicit confirmation that the new skill's SKILL.md lists its consumers AND every consumer agent's SKILL.md points back.

**Minimal report template:**

```markdown
# Skill Impact Audit: {skill-name}

**Date:** {YYYY-MM-DD}
**Author:** {agent or human}

## Skill Purpose
{One paragraph.}

## Impact Matrix
| Skill | Agent | Reason |
|-------|-------|--------|
| ...   | ...   | ...    |

## Update Status
| Agent | File | Status | Notes |
|-------|------|--------|-------|
| ...   | ...  | updated / skipped | ... |

## Skipped Agents
- {Agent}: {rationale}

## Bidirectional Cross-Link Confirmation
- New skill -> consumers: {confirmed | gap}
- Each consumer -> new skill: {confirmed | gap}
```

The report is part of the shipment; reference it in the PR / change description. Without the report, the skill is not shippable.

#### 5.6 Re-trigger the Gate on Material Changes

This gate runs on initial skill creation AND on any material change to a skill's surface area:

- New capability added
- Ownership boundary shifted (`owns` / `does_not_own` changed)
- Consumer-facing API or workflow changed

Cosmetic edits (typos, formatting) do not re-trigger the gate. When in doubt, run the gate; it is cheap to confirm and expensive to skip.

### Step 6: Packaging a Skill

Once development of the skill is complete AND the Step 5 impact audit has been completed and documented, it must be packaged into a distributable .skill file that gets shared with the user. The packaging process automatically validates the skill first to ensure it meets all requirements:

```bash
scripts/package_skill.py <path/to/skill-folder>
```

Optional output directory specification:

```bash
scripts/package_skill.py <path/to/skill-folder> ./dist
```

The packaging script will:

1. **Validate** the skill automatically, checking:
   - YAML frontmatter format and required fields
   - Skill naming conventions and directory structure
   - Description completeness and quality
   - File organization and resource references

2. **Package** the skill if validation passes, creating a .skill file named after the skill (e.g., `my-skill.skill`) that includes all files and maintains the proper directory structure for distribution. The .skill file is a zip file with a .skill extension.

   Security restriction: symlinks are rejected and packaging fails when any symlink is present.

If validation fails, the script will report the errors and exit without creating a package. Fix any validation errors and run the packaging command again.

### Step 7: Iterate

After testing the skill, users may request improvements. Often this happens right after using the skill, with fresh context of how the skill performed.

**Iteration workflow:**

1. Use the skill on real tasks
2. Notice struggles or inefficiencies
3. Identify how SKILL.md or bundled resources should be updated
4. Implement changes and test again

---
Part of: [[skills/skill-creator/SKILL.md]]
