---
name: react-code-quality
description: >-
  Run read-only React, Next.js, Vite, or React Native diagnostics before accepting
  agent-authored frontend changes. Use this skill when reviewing React code,
  preparing a frontend PR, interpreting React Doctor output, or deciding whether
  frontend fixes need human approval. Complements vercel-react-best-practices by
  owning tool execution and score interpretation rather than rule authorship.
version: 1.0.0
author: ASA
trigger-phrases:
  - "run React Doctor"
  - "React code quality gate"
  - "frontend health score"
  - "review React diagnostics"
  - "agent wrote React"
  - "react-doctor wrapper"
metadata:
  domains:
    - frontend-quality
    - read-only-diagnostics
  owns:
    - React Doctor execution policy
    - frontend diagnostic score interpretation
    - read-only React PR quality gate
---

# React Code Quality

Use this skill when an agent has written or modified React, Next.js, Vite, or React Native code and the workspace needs an objective read-only diagnostic pass before review or merge. This skill owns **tool execution policy and score interpretation**. It does not own the React performance rule catalog, which remains in `skills/vercel/react-best-practices/`.

## Workflow

First, confirm the repository doctrine for the target project and run only read-only diagnostics. If the target path is a React project, run `scripts/run-react-doctor.sh` with a project path from this skill. The wrapper requires explicit network approval through `ALLOW_NPX_NETWORK=1` before it downloads the upstream package through `npx`, so it will not silently pull code from the internet.

Second, interpret the result as a gate. A high score is evidence, not a merge approval. A low score should produce a concise remediation plan with file paths, likely rule categories, and a distinction between fixes the agent can safely make and fixes that need product or design approval.

| Score Band | Default Action | Notes |
|---|---|---|
| 90 to 100 | Pass with normal review | Still check accessibility and security findings. |
| 75 to 89 | Pass with warnings | Fix clear mechanical issues before merge when possible. |
| 50 to 74 | Hold for remediation | Produce a focused fix plan and rerun diagnostics. |
| Below 50 | Block until reviewed | Treat as broad architectural risk, not a quick lint failure. |

## Safety Boundaries

The wrapper must be treated as a **read-only quality gate**. Do not run upstream auto-install commands that modify agent instructions, do not commit generated output automatically, and do not use GitHub token powered PR comments without narrow repository permission review. If this skill is used to change other skills, routes, or validation gates, invoke `meta-tool-governance` first.

## References

- `references/react-doctor-wrapper.md`
- `scripts/run-react-doctor.sh`
- `skills/vercel/react-best-practices/SKILL.md`
