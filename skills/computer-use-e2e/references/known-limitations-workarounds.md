# Known Limitations & Workarounds

### 1. Rate Limiting (20 actions/min)

**Issue:** Anthropic Computer Use has a 20-action-per-minute hard limit.

**Workaround:** RateLimiter automatically waits when limit reached. No need to handle manually.

```python
# This will wait if limit reached
result = tester.run_action(session_id, "screenshot")
```

### 2. Vision Failures

**Issue:** Claude's vision sometimes fails to identify UI elements (especially custom/styled controls).

**Workaround:** Fall back to click by coordinates + error detection.

```python
try:
    analysis = session.analyze_screenshot("Find the login button")
except APIError:
    # Fall back to coordinate-based click
    session.click(x=100, y=300)
```

### 3. Dynamic Content (AJAX, SPAs)

**Issue:** Screenshot analysis may lag behind actual DOM state.

**Workaround:** Use SmartWait to detect page load via screenshot changes, not hardcoded delays.

```python
from optimization_layer import SmartWait

smart_wait = SmartWait(tester, session_id)
before_hash = tester.get_session(session_id).current_screenshot_hash
smart_wait.wait_for_page_load(before_hash)  # Detects when page has loaded
```

---
