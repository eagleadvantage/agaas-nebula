# Meta-Tool Review: github

**Date:** 2026-05-05
**Reviewer:** ASA

## Purpose
This skill documents the standard operating procedure for interacting with GitHub repositories in the OpenClaw workspace, specifically addressing the known issue of large push timeouts and the Orphan Snapshot Strategy used to resolve them.

## Compliance Check
- [x] Does not modify core agent reasoning (that belongs in `metacognition-agent-loop`)
- [x] Does not modify channel routing (that belongs in `channel-routing`)
- [x] Does not modify skill creation (that belongs in `skill-creator`)
- [x] Solves a specific operational problem (GitHub push timeouts)
- [x] Follows MECE principles (no overlap with `workspace-git-sync`, which handles automated sync governance, whereas this handles manual interaction and timeout resolution)

## Approval
Approved for deployment.
