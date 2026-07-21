# Acceptable Use Gate for Stealth-Style Browser Backends

This gate must be completed before any CloakBrowser-like backend is installed, configured, or launched.

```json
{
  "target_domain": "example.com",
  "purpose": "first-party QA testing",
  "authorization_basis": "user owns the property",
  "explicit_user_approval": true,
  "prohibited_use_checked": true,
  "local_only_debug_port": true,
  "logging_path": "reports/browser-automation/DATE.md",
  "rollback_method": "disable backend and return to standard browser harness"
}
```

If any field is missing or false, do not proceed.
