---
name: governed-stealth-browser
description: >-
  Govern exceptional stealth-browser or anti-detection automation requests. Use
  this skill only when a user explicitly asks about CloakBrowser-like browser
  backends, bot-detection edge cases, first-party automation testing, or a
  browser backend that could change identity, fingerprinting, or detection
  behavior. Disabled by default.
version: 1.0.0
author: ASA
trigger-phrases:
  - "stealth browser"
  - "CloakBrowser"
  - "anti-detection browser"
  - "browser fingerprint automation"
  - "governed browser backend"
metadata:
  domains:
    - browser-automation
    - security-governance
  owns:
    - stealth browser acceptable-use gate
    - disabled-by-default browser backend policy
    - local-only CDP safety checklist
---

# Governed Stealth Browser

Use this skill only for exceptional browser automation discussions where the requested backend changes fingerprinting, detection behavior, or automation visibility. The default workspace browser remains the ordinary approved browser harness. This skill is **disabled by default** and exists to prevent accidental adoption of risky anti-detection tooling.

## Mandatory Gate

Before any stealth-style backend can be used, the agent must document the target domain, purpose, authorization basis, user approval, local-only binding, logging path, and rollback method. Do not use this capability for credential stuffing, spam, fraud, evading access controls, abusive scraping, payment flows, or violating a service's terms.

| Gate | Requirement |
|---|---|
| Purpose | Legitimate first-party testing or explicitly authorized workflow. |
| Approval | User explicitly approves the exact target and method. |
| Network binding | CDP and debug ports remain local-only. |
| Logging | Target, purpose, time, and operator are recorded. |
| Rollback | Backend can be disabled without affecting normal browser automation. |

## References

- `references/acceptable-use-gate.md`
- `scripts/preflight-stealth-browser-request.py`
- `skills/browser-harness/SKILL.md`
- `skills/security/SKILL.md`
- `skills/meta-tool-governance/META_TOOL_REVIEW_DOCTRINE.md` — review stealth-browser tools before any operational browser automation.
