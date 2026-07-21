# Effort to adopt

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
