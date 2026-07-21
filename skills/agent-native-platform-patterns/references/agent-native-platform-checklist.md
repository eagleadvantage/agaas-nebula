# Agent-Native Platform Checklist

Use this checklist before adapting any vertical agent platform.

| Question | Acceptable Answer |
|---|---|
| Are read and write APIs separated? | Yes, with different credentials or approval paths. |
| Can every external side effect run in dry-run mode? | Yes. |
| Is there a domain-risk owner? | Named in the PR or project plan. |
| Are credentials stored outside source control? | Yes. |
| Can a human audit what happened? | Logs and dashboard exist. |
| Is rollback defined? | Disable route, revoke credential, restore previous config. |

A platform that fails any row remains a reference pattern, not an operational integration.
