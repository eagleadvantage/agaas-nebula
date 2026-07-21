# Meta-Tool Review: metacognition-agent-loop

**Date:** 2026-05-05
**Reviewer:** Manus AI
**Status:** Approved

## 1. Purpose and Classification
This skill is classified as a meta-tool because it documents core reasoning **doctrine** for all OpenClaw agents. It establishes the mandatory 5-step Agent Loop to prevent lazy-loading drift and ensure agents pull necessary skills before executing tasks.

## 2. Validation Categories
- **Safety:** The loop explicitly requires agents to read skills (like `json-safe-file-writing`) before acting, significantly reducing the risk of destructive actions or corrupted files.
- **Context Efficiency:** By enforcing the "Think & Decompose" step, agents only load the skills they actually need, preserving the context window and preventing gateway buffer overflows.
- **MECE Compliance:** This skill owns the *reasoning process* exclusively. It does not duplicate the *content* of other skills, but rather dictates *when* and *how* to load them.

## 3. Artifact Requirements
- The skill is fully compliant with the `agentskills.io` specification.
- The frontmatter is correctly formatted.
- The description is clear and triggering.
- The body is concise and actionable.

## 4. Conclusion
The `metacognition-agent-loop` skill is approved for release. It fills a critical gap in the fleet's operational discipline and directly addresses the root cause of recent systemic failures.

---
Part of: [[skills/metacognition-agent-loop/SKILL.md]]
