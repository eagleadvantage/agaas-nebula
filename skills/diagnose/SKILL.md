---
name: diagnose
description: >-
  Disciplined diagnosis loop for debugging and fixing issues. Use when a test
  fails, an error occurs, or a bug needs to be identified and resolved.
version: 1.0.0
author: ASA
trigger-phrases:
  - "diagnose"
---

# Diagnose

When an issue occurs, do not guess or immediately rewrite code. Follow this disciplined diagnosis loop:

1. **Reproduce the Issue:** Ensure you can consistently reproduce the error or failure.
2. **Gather Evidence:** Use tools to inspect logs, state, and relevant code. Do not assume you know the cause.
3. **Formulate Hypotheses:** List the most likely causes based on the evidence.
4. **Test Hypotheses:** Systematically test each hypothesis to isolate the root cause.
5. **Implement Fix:** Once the root cause is confirmed, implement the smallest, most targeted fix possible.
6. **Verify Fix:** Run tests or reproduce the scenario to confirm the issue is resolved and no regressions were introduced.

## See Also
- [[skills/workflow-debugging/SKILL.md]]
