# Integration Points

### Company Context Trigger

Before generating cold email, load company context to match voice and positioning:

```bash
For Eagle Advantage: use operator-to-operator voice + contractor ICP context
For SER (if selling): use confident/neighborly voice + homeowner context (rare for SER outreach)
For a-company/SiteOS: use sober/technical voice + clinical research context
For a-company: use warm/thoughtful voice (likely inbound only, not cold outreach)
```bash

### Deployment Triggers

- **ORCHESTRATOR** (Eagle Advantage): generates cold email sequences for contractor outreach (primary use case)
- **OJU ASA** (SER): generates email templates for partnership/referral outreach (secondary use)
- **ASA general:** generates cold email for new business development across all companies

### Related Skills

- `company-operating-context` -- load before generating to match voice and buyer context
- `copywriting` -- if individual email copy needs tightening, route to copywriting skill
- `sales-enablement` -- after cold email sequence is written, use to build sales collateral referenced in emails
