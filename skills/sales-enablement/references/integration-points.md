# Integration Points

### Company Context Trigger

Before generating sales enablement collateral, load company context to match voice and buyer context:

```bash
For Eagle Advantage: operator-to-operator voice, B2B contractor buyer context
For SER: confident/direct voice, homeowner buyer context
For a-company/SiteOS: sober/technical voice, clinical ops director context
```bash

### Deployment Triggers

- **ORCHESTRATOR** (Eagle Advantage): primary use case -- generates pitch decks, case studies, discovery scripts, competitive briefs for contractor outreach
- **OJU ASA** (SER): secondary use -- generates discovery scripts for service sales reps
- **ASA general:** generates sales collateral across all companies as needed

### Related Skills

- `copywriting` -- use for specific copy tightening within collateral
- `company-operating-context` -- load before every generation to match voice and buyer context
- `cold-email` -- cold email references sales collateral (demos, case studies); align messaging

---
Part of: [[skills/sales-enablement/SKILL.md]]
