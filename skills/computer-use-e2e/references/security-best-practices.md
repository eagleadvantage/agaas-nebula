# Security & Best Practices

### Credentials

Never hardcode credentials in tests. Use environment variables or secure vaults:

```python
import os

email = os.getenv("TEST_EMAIL")
password = os.getenv("TEST_PASSWORD")

login = LoginFlow(tester, session_id)
login.run(email=email, password=password)
```

### Test Data

Use temporary test accounts or sandboxes. Never test against production with real data.

### Screenshot Storage

Screenshots may contain sensitive information (passwords in forms, user data on pages). Store securely and sanitize before sharing logs.

---
