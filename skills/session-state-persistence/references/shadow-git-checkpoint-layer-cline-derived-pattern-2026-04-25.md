# Shadow Git Checkpoint Layer (Cline-Derived Pattern, 2026-04-25)

**Capability extension.** Adds a third storage layer to the patterns above. Does NOT replace event capture (Part 1), priority-tiered snapshots (Part 2), or Session Guide injection (Part 3). Use it when those layers need a versioned, file-level rollback target underneath them.

**Source:** Investigation report `reports/investigations/cline-integration-opportunities-2026-04-25.md`, "Checkpoint/Restore Snapshots" section. Cline ships this in production via gRPC-streamed checkpoint events.

### When This Layer Earns Its Cost

Add shadow git checkpoints when **all three** are true:

1. The work modifies files on disk (code, configs, generated artifacts -- not pure JSON state)
2. The session is long-running or expensive to redo (ORCHESTRATOR EPIC dispatch, code-heavy refactors, multi-step generation)
3. You need a 30-day audit trail or surgical rollback (revert one step without losing later context)

For pure-JSON state, ambient quick tasks, or anything that re-runs cheaply: **skip this layer**. The existing snapshot patterns are enough.

### Shadow Git Mechanism

A **shadow git repo** is a hidden git repository at `.cline/checkpoints/` (or equivalent path) that tracks workspace files independently of the user's main `.git/`. Every step of a task gets its own commit:

```bash
# Initialize once per workspace (idempotent)
git --git-dir=.cline/checkpoints/.git --work-tree=. init

# Commit at each checkpoint (per task step)
git --git-dir=.cline/checkpoints/.git --work-tree=. add -A
git --git-dir=.cline/checkpoints/.git --work-tree=. commit -m "checkpoint: ${taskId}-step-${n}" --allow-empty
```

Key properties:

- **Isolated from main git:** `--git-dir` points at the shadow repo; the user's `.git/` is never touched. No accidental commits to their branches.
- **Per-step granularity:** Every meaningful workflow step commits. A 12-step EPIC produces 12 checkpoint commits.
- **Identified by hash + metadata:** Each checkpoint is `(commitHash, taskId, timestamp, cwdHash)`. Store this tuple in your event log (Part 1) so snapshots can reference checkpoints.
- **Restore via git reset:** `git --git-dir=.cline/checkpoints/.git --work-tree=. reset --hard <commitHash>` reverts files. Two modes (per Cline):
  - `RESTORE_WORKSPACE_ONLY` -- files only, message history kept
  - `RESTORE_TASK_AND_WORKSPACE` -- full rollback (files + event log truncation)

### Hybrid Strategy: Three Layers, Different Speeds

Layer this on top of the patterns already in this skill:

| Layer | Storage | Recovery speed | Persistence | Use case |
|-------|---------|----------------|-------------|----------|
| 1. Context-mode | In-memory FTS5 | <100ms | Session-bound | Fast in-session recall |
| 2. Event log + snapshots | SQLite/JSON (Parts 1-2) | seconds | Workspace-bound | Compaction recovery, decisions, blockers |
| 3. Shadow git | `.cline/checkpoints/.git` | seconds-to-minutes | 30-day audit trail | File-level rollback, compliance |

**Decision matrix:**

- Last-used checkpoint, same session -> Layer 1 (context-mode)
- Resume after compaction, recent work -> Layer 2 (snapshots + Session Guide)
- Roll back a specific file change from 4 hours ago -> Layer 3 (shadow git reset)
- Audit "what did the agent do during EPIC EA-042?" -> Layer 3 (git log)
- Restore exact disk state from step 7 of a 12-step dispatch -> Layer 3 (git reset to that commit)

**Cost tradeoff:** Git operations are slower (50-500ms per commit on a typical workspace) and consume disk. Context-mode reads are <100ms but ephemeral. Snapshots sit between. Layer 3 only kicks in when Layers 1 and 2 cannot answer the question.

### Implementation Pattern (Dual-Layer)

This is the `createCheckpoint()` pattern from the investigation report, adapted to coexist with the event capture and snapshot patterns above:

```typescript
import { execSync } from "child_process";
import * as fs from "fs";
import * as path from "path";

interface CheckpointMetadata {
  taskId: string;
  stepNumber: number;
  timestamp: number;
  commitHash: string;
  filesChanged: string[];
  cwdHash: string;
}

interface ContextModeStore {
  store(key: string, value: unknown): void;
  get(key: string): unknown;
}

class CheckpointManager {
  private shadowGitDir: string;
  private workspace: string;
  private contextMode: ContextModeStore;

  constructor(workspace: string, contextMode: ContextModeStore) {
    this.workspace = workspace;
    this.shadowGitDir = path.join(workspace, ".cline", "checkpoints", ".git");
    this.contextMode = contextMode;
    this.ensureShadowRepo();
  }

  private ensureShadowRepo(): void {
    if (!fs.existsSync(this.shadowGitDir)) {
      fs.mkdirSync(path.dirname(this.shadowGitDir), { recursive: true });
      this.git("init");
      // Mark shadow repo so it never gets confused with main git
      this.git("config", "user.email", "checkpoint@agent.local");
      this.git("config", "user.name", "checkpoint-bot");
    }
  }

  private git(...args: string[]): string {
    const cmd = [
      "git",
      `--git-dir=${this.shadowGitDir}`,
      `--work-tree=${this.workspace}`,
      ...args,
    ].join(" ");
    return execSync(cmd, { encoding: "utf8" }).trim();
  }

  /**
   * Create a checkpoint at this workflow step.
   * Layer 3 (git): permanent commit for audit trail.
   * Layer 1 (context-mode): in-memory pointer for fast recovery.
   * The Layer 2 event log (see Part 1) should also receive an event referencing commitHash.
   */
  createCheckpoint(taskId: string, stepNumber: number): CheckpointMetadata {
    // Layer 3: shadow git commit
    this.git("add", "-A");
    // --allow-empty so we always get a commit, even if no files changed
    this.git("commit", "--allow-empty", "-m", `"checkpoint: ${taskId}-step-${stepNumber}"`);
    const commitHash = this.git("rev-parse", "HEAD");

    // Compute changed files vs. previous checkpoint (for the snapshot summary)
    let filesChanged: string[] = [];
    try {
      const diffOutput = this.git("diff", "--name-only", "HEAD~1", "HEAD");
      filesChanged = diffOutput.split("\n").filter(Boolean);
    } catch {
      // First commit, no parent
    }

    const metadata: CheckpointMetadata = {
      taskId,
      stepNumber,
      timestamp: Date.now(),
      commitHash,
      filesChanged,
      cwdHash: this.hashWorkspace(),
    };

    // Layer 1: context-mode store (fast in-session recall)
    this.contextMode.store(`checkpoint:${taskId}:${stepNumber}`, metadata);
    this.contextMode.store(`checkpoint:${taskId}:latest`, metadata);

    // Layer 2 integration: caller should log an event using the patterns from Part 1
    // Example (caller code, not inside this method):
    //   logEvent({
    //     type: "checkpoint",
    //     action: "createCheckpoint",
    //     priority: "HIGH",
    //     details: { taskId, commitHash, stepNumber }
    //   });

    return metadata;
  }

  /**
   * Restore workspace to a previous checkpoint.
   * mode = "workspace_only": files reset, event log untouched
   * mode = "task_and_workspace": files reset AND caller should truncate event log
   */
  restoreCheckpoint(
    commitHash: string,
    mode: "workspace_only" | "task_and_workspace",
  ): void {
    this.git("reset", "--hard", commitHash);
    // Caller is responsible for the Layer 2 event log truncation when mode === "task_and_workspace"
  }

  /**
   * Diff the current workspace against a checkpoint without restoring.
   * Useful before committing to a rollback.
   */
  diffAgainstCheckpoint(commitHash: string): string {
    return this.git("diff", commitHash, "HEAD");
  }

  private hashWorkspace(): string {
    // Stable identifier for the workspace (path-based hash is fine here)
    return require("crypto")
      .createHash("sha1")
      .update(this.workspace)
      .digest("hex")
      .slice(0, 12);
  }
}
```

**Notes on the pattern:**

- `--allow-empty` matters. Some workflow steps modify no files (a decision-only step) but you still want a checkpoint anchor for the event log to reference.
- `cwdHash` lets a single shadow git infrastructure serve multiple workspaces without collision (Cline does this).
- The `contextMode.store(...)` calls are deliberately small -- just the metadata, not file contents. Files live in git.
- The `// Layer 2 integration` comment is intentional: this manager does not call into your event log. Keep concerns separated. The caller logs the event referencing `commitHash`.

### When NOT to Use Shadow Git

Skip this layer entirely when:

- **Tasks complete in under a minute.** Git overhead (init + commits) exceeds the cost of just redoing the work.
- **State is pure JSON.** The existing SQLite/JSON event log + snapshot patterns from Parts 1-2 already version it. Adding git is redundant.
- **Workspace is huge (>500 MB).** Git operations slow down nonlinearly. Use a directory allowlist or stick with snapshots.
- **No file modifications expected.** Pure orchestration tasks (ORCHESTRATOR dispatch coordination that only calls APIs and updates state files) are well-served by Layers 1 and 2 alone.
- **Strong existing VCS integration.** If the agent already commits to a feature branch in the user's main git, that branch IS the audit trail. Don't double-track.

Decision rule: if the task could be redone in under 5 minutes from a snapshot alone, you do not need shadow git. Reserve it for the cases where redo is expensive.

### Cross-References

- Event capture and priority tiers: see Part 1 above (log every checkpoint as a HIGH-priority event with `commitHash` in details).
- Snapshot building: see Part 2 (Tier 1 snapshot should reference the latest `commitHash` in `critical_state`).
- Session Guide injection: see Part 3 (include "Last checkpoint: `<commitHash>` at step N" in section 2 "Last Action").
- Atomic writes for checkpoint metadata files: see `json-safe-file-writing` skill.
- Anti-runaway-loop integration: when the loop breaker fires, the latest checkpoint hash is the safe rollback target.


---

---
Part of: [[skills/session-state-persistence/SKILL.md]]
