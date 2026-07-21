# React Doctor Wrapper Notes

React Doctor is used here as an external diagnostic, not as executable doctrine. The upstream README describes a CLI and GitHub Action for React code health scoring. In this workspace the first integration is intentionally narrower: local, explicit, read-only scans.

## Invocation Contract

```bash
ALLOW_NPX_NETWORK=1 skills/react-code-quality/scripts/run-react-doctor.sh /path/to/project
```

The wrapper creates a report directory under `/tmp/openclaw-react-doctor-reports/` and writes stdout/stderr for auditability. It does not commit, format, patch, or install best-practice files into the project.

## Review Checklist

| Question | Required Answer Before Acting |
|---|---|
| Is the target path a real project directory? | Yes. |
| Did the workspace or repository doctrine permit diagnostics? | Yes. |
| Was network package execution explicitly allowed? | `ALLOW_NPX_NETWORK=1`. |
| Did the scan output identify actionable file paths? | Capture them in the PR note. |
| Are proposed fixes mechanical and safe? | If not, request human approval. |

## Rollback

No source files should be changed by the wrapper. Delete the `/tmp/openclaw-react-doctor-reports/<timestamp>/` report directory to remove local diagnostic artifacts.

---
Part of: [[skills/react-code-quality/SKILL.md]]
