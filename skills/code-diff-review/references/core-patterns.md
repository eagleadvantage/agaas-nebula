# Core patterns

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
