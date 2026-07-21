# Integration with existing skills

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
