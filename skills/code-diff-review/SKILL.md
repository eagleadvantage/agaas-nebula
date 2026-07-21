---
name: code-diff-review
description: >-
  Compute structured code diffs (Myers algorithm), parse SEARCH/REPLACE and
  ApplyPatch formats, and produce pre-apply visualizations for human review (Slack
  block-kit, terminal, PR previews). Ported from Cline's DiffComputer pattern.
version: 1.0.0
author: SCRIBE
trigger-phrases:
  - "compute code diffs"
  - "Myers algorithm"
  - "pre-apply preview"
  - "Slack diff visualization"
  - "PR review"
---

# code-diff-review

Structured diff computation and visualization for pre-apply human review.
Ported from Cline's `DiffComputer.ts` pattern (Myers diff via the `diff`
library). Source: investigation report `cline-integration-opportunities-2026-04-25.md`,
section 1 ("Code Diff & Approval Pattern").

## What this skill owns exclusively

- **Diff computation**: parsing SEARCH/REPLACE and ApplyPatch input formats,
  running Myers diff to produce typed `DiffBlock[]` output.
- **Structured diff output**: the `ComputedDiff` schema (blocks, additions,
  deletions, context lines).
- **Visualization patterns**: rendering diffs as terminal output, GitHub-style
  unified diffs, and Slack block-kit payloads (block-kit *structure* only --
  posting belongs to the `slack` skill).
- **Pre-apply preview**: computing diffs *before* mutating files so a human
  reviewer sees exactly what will change.

### What this skill does NOT own

- **When to gate** a change for human review -- see `human-in-the-loop-gates`.
- **Approval routing** (which channel, which approver, escalation) -- see
  `vibe-orchestrator`.
- **Slack message posting / reactions / threads** -- see `slack` skill.
- **Git apply / merge mechanics** -- handled by callers (n8n workflows,
  ORCHESTRATOR pipeline).
- **Logical interrogation of the change** (does this diff make logical sense given the stated goal? does it introduce a false dichotomy, hasty generalization, or sunk-cost fallacy?) -- see [[`skills/socratic-reasoner/SKILL.md`]]. Run `python3 tools/fallacy-scan.py` on the PR description and `python3 tools/socratic-elenchus.py` on the design claim before approving significant changes.

## Why this matters here

the owner runs an ORCHESTRATOR PR Reviewer-Merger n8n workflow that today merges PRs
without a structured pre-merge preview. Per the investigation report
(section 1, "Integration Opportunity"), adopting Cline's diff pattern unlocks:

1. **Pre-merge diff preview** posted to `#dispatchers` before merge.
2. **Reaction-based approval** (✅ / ❌ / 🔁) on a single Slack message.
3. **Atomic merge** keyed off reviewed diff-block IDs.
4. **Rollback capability** via stored diff metadata.

The investigation rates this **LOW effort (1-2 weeks)** because
`DiffComputer` is pure TypeScript with one dependency (`diff`). Cost
estimate: $50-100 for Slack API + bundling. Timeline: 1 week to port,
1 week for Slack UX.

## Core patterns

### 1. Output schema (canonical)

Match Cline's shape so downstream tools stay portable:

```typescript
export type DiffLineType = "add" | "remove" | "context"

export interface DiffLine {
  type: DiffLineType
  content: string
  oldLineNumber?: number  // present for "remove" and "context"
  newLineNumber?: number  // present for "add" and "context"
}

export interface DiffBlock {
  lines: DiffLine[]
  additions: number
  deletions: number
  searchText?: string   // original SEARCH payload, when applicable
  replaceText?: string  // original REPLACE payload, when applicable
}

export interface ComputedDiff {
  blocks: DiffBlock[]
  totalAdditions: number
  totalDeletions: number
}
```

One `DiffBlock` per SEARCH/REPLACE pair (or per `*** Begin Patch` hunk).
Never collapse blocks: reviewers approve at block granularity.

### 2. Compute a diff with the `diff` library (Myers)

```typescript
import { diffLines, Change } from "diff"

export function computeBlock(oldText: string, newText: string): DiffBlock {
  const changes: Change[] = diffLines(oldText, newText)
  const lines: DiffLine[] = []
  let oldNo = 1
  let newNo = 1
  let additions = 0
  let deletions = 0

  for (const ch of changes) {
    const split = ch.value.replace(/\n$/, "").split("\n")
    for (const content of split) {
      if (ch.added) {
        lines.push({ type: "add", content, newLineNumber: newNo++ })
        additions++
      } else if (ch.removed) {
        lines.push({ type: "remove", content, oldLineNumber: oldNo++ })
        deletions++
      } else {
        lines.push({
          type: "context",
          content,
          oldLineNumber: oldNo++,
          newLineNumber: newNo++,
        })
      }
    }
  }
  return { lines, additions, deletions }
}
```

`diffLines` is the Myers implementation in the `diff` package. Use
`diffWordsWithSpace` for inline word-level highlighting on a single
changed line. Default to line-level for code review readability.

### 3. Parse SEARCH/REPLACE format

Delimiters (exactly as Cline emits them):

```
------- SEARCH
<old text>
=======
<new text>
+++++++ REPLACE
```

```typescript
const SR_RE =
  /-{7}\s*SEARCH\s*\n([\s\S]*?)\n={7}\s*\n([\s\S]*?)\n\+{7}\s*REPLACE/g

export function parseSearchReplace(input: string): Array<{ search: string; replace: string }> {
  const out: Array<{ search: string; replace: string }> = []
  let m: RegExpExecArray | null
  while ((m = SR_RE.exec(input)) !== null) {
    out.push({ search: m[1], replace: m[2] })
  }
  return out
}
```

Each match becomes one `DiffBlock` via `computeBlock(search, replace)`.
Carry `searchText` / `replaceText` on the block so callers can re-apply
or roll back.

### 4. Parse ApplyPatch format

```
*** Begin Patch
*** Update File: path/to/file.ts
@@ context
- old line
+ new line
*** End Patch
```

```typescript
export function parseApplyPatch(input: string): DiffBlock[] {
  const body = input
    .replace(/^\*\*\* Begin Patch\s*\n/, "")
    .replace(/\n\*\*\* End Patch\s*$/, "")
  const blocks: DiffBlock[] = []
  let current: DiffLine[] = []
  let adds = 0
  let dels = 0
  for (const raw of body.split("\n")) {
    if (raw.startsWith("*** ")) {
      if (current.length) {
        blocks.push({ lines: current, additions: adds, deletions: dels })
        current = []; adds = 0; dels = 0
      }
      continue
    }
    if (raw.startsWith("+")) { current.push({ type: "add", content: raw.slice(1) }); adds++ }
    else if (raw.startsWith("-")) { current.push({ type: "remove", content: raw.slice(1) }); dels++ }
    else { current.push({ type: "context", content: raw.replace(/^ /, "") }) }
  }
  if (current.length) blocks.push({ lines: current, additions: adds, deletions: dels })
  return blocks
}
```

Both parsers funnel into the same `ComputedDiff` so visualizers stay
format-agnostic.

### 5. Pre-apply visualization (terminal)

Always render *before* writing files. This is the core safety property
from Cline's pattern (report section 1: "Diff is computed BEFORE file
changes are written").

```typescript
export function renderTerminal(diff: ComputedDiff): string {
  const out: string[] = []
  out.push(`+${diff.totalAdditions} -${diff.totalDeletions} across ${diff.blocks.length} block(s)`)
  for (const [i, block] of diff.blocks.entries()) {
    out.push(`\n@@ block ${i + 1} (+${block.additions} -${block.deletions}) @@`)
    for (const ln of block.lines) {
      const prefix = ln.type === "add" ? "+ " : ln.type === "remove" ? "- " : "  "
      out.push(prefix + ln.content)
    }
  }
  return out.join("\n")
}
```

### 6. Slack block-kit visualization

Produce the *payload structure* only. Posting is the `slack` skill's job.
Slack code blocks have a ~3000-char practical limit per block; split
large diffs and add a "Show full diff" link to a paste service.

```typescript
export interface SlackDiffPayload {
  blocks: unknown[]  // Slack block-kit blocks
  fallbackText: string
}

const MAX_INLINE_LINES = 50  // matches investigation report recommendation

export function renderSlackBlocks(diff: ComputedDiff, opts: {
  title: string
  fullDiffUrl?: string
}): SlackDiffPayload {
  const summary =
    `*${opts.title}*  +${diff.totalAdditions} -${diff.totalDeletions}` +
    `  (${diff.blocks.length} block${diff.blocks.length === 1 ? "" : "s"})`

  const flatLines = diff.blocks.flatMap((b) => b.lines)
  const truncated = flatLines.length > MAX_INLINE_LINES
  const shown = truncated ? flatLines.slice(0, MAX_INLINE_LINES) : flatLines
  const code = shown
    .map((ln) =>
      (ln.type === "add" ? "+ " : ln.type === "remove" ? "- " : "  ") + ln.content,
    )
    .join("\n")

  const blocks: unknown[] = [
    { type: "section", text: { type: "mrkdwn", text: summary } },
    { type: "section", text: { type: "mrkdwn", text: "```diff\n" + code + "\n```" } },
  ]
  if (truncated && opts.fullDiffUrl) {
    blocks.push({
      type: "context",
      elements: [
        { type: "mrkdwn", text: `Truncated. <${opts.fullDiffUrl}|Show full diff>` },
      ],
    })
  }
  return { blocks, fallbackText: summary.replace(/\*/g, "") }
}
```

Reviewers react with ✅ / ❌ / 🔁 on the posted message. Mapping
reactions to approval state is owned by `human-in-the-loop-gates` and
`vibe-orchestrator`; this skill stops at the payload boundary.

## Integration with existing skills

| Concern | Skill | Boundary |
|---|---|---|
| Decide *whether* a diff needs human review | `human-in-the-loop-gates` | calls into `code-diff-review` to compute the preview, then gates on it |
| Route the preview to the right approver / channel | `vibe-orchestrator` | consumes `SlackDiffPayload` from this skill |
| Actually post to Slack and read reactions | `slack` | receives the block-kit payload from this skill |
| Run the n8n PR Reviewer-Merger pipeline | `n8n` | invokes a CLI / MCP wrapper around `computeBlock` and `renderSlackBlocks` |
| ORCHESTRATOR PR review flow | `orchestrator-taskflow` | the consumer of pre-merge previews described in the investigation report |

Recommended wiring (per investigation report, "Integration Opportunity"):

1. n8n PR webhook fires.
2. Workflow node calls a thin CLI wrapping this skill's parsers +
   `computeBlock` to produce a `ComputedDiff`.
3. `renderSlackBlocks` builds the payload.
4. `human-in-the-loop-gates` decides this diff requires review.
5. `vibe-orchestrator` chooses `#dispatchers` and an approver.
6. `slack` skill posts the message and watches reactions.
7. On ✅, n8n merges; diff metadata is stored in `STATE.json` for
   the rollback path described in the report.

## Effort to adopt

Per the investigation report, section 1: **LOW, 1-2 weeks total.**

Porting checklist (verbatim from the report, section 1):

- [ ] Copy `DiffComputer.ts` -> `tools/diff-computer.ts`
- [ ] Wrap in a CLI tool or MCP server for invocation from n8n
- [ ] Create a Slack block-kit wrapper to visualize diffs in-channel
      (code blocks + reactions for approval)

Suggested split:

- **Week 1**: port parsers + `computeBlock`, ship CLI, unit-test against
  fixtures from real ORCHESTRATOR PRs.
- **Week 2**: ship `renderSlackBlocks`, integrate with the n8n PR
  Reviewer-Merger workflow, dry-run on five historical PRs before
  enabling on live merges.

Cost estimate from the report: **$50-100** for Slack API usage + bundling.

## Operational notes

- Always compute diffs against the *current* file on disk, not against a
  cached version. Stale base text is the most common source of bad
  previews.
- Normalize line endings to `\n` before diffing. CRLF noise will fill a
  block with phantom changes.
- For binary files, refuse to diff: emit a single block with one
  `context` line `"<binary file: N bytes>"` and let the gate skill
  decide policy.
- Cap inline Slack rendering at 50 lines (report recommendation,
  section 1, "Slack Integration Potential"). Spill to a paste link past
  that.
- Preserve `searchText` / `replaceText` on every block so callers can
  reverse a merge using the exact original payload.

## References

- Investigation report: `reports/investigations/cline-integration-opportunities-2026-04-25.md`,
  section 1 "Code Diff & Approval Pattern" (effort, cost, and timeline
  numbers cited above come from this section).
- Upstream reference: Cline `DiffComputer.ts` (Myers diff via the `diff`
  npm package).

## Known Gotchas

See references and operational notes for known limitations.

---

## See Also (Cross-References)

**Code review and diff analysis:**
- [[AGENTS.md#Approval Routing (CANONICAL -- 2026-04-21)]] -- PR approval workflow
- [[skills/workflow-debugging/SKILL.md]] -- code quality patterns
