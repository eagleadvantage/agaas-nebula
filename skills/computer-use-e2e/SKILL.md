---
name: computer-use-e2e
description: >-
  Computer Use E2E skill.
version: 1.0.0
author: ASA
trigger-phrases:
  - "computer use e2e"
---

# SKILL.md - Computer Use E2E Testing Integration
# Claude Sonnet Computer Use capability for visual, accessible, cost-optimized E2E testing

---

## Overview

This skill integrates Claude Sonnet's Computer Use capability into Eagle Advantage E2E testing, eliminating brittle CSS selectors and enabling visual regression detection and accessibility testing.

**Key Goals:**
- Replace CSS selector-based testing with vision-based interaction
- Detect visual regressions with before/after screenshot comparison
- Validate WCAG 2.1 accessibility compliance automatically
- Keep costs low: <1¢ per test case via batching and caching
- Rate limit: 20 actions/min (Anthropic API constraint)

**Status:** Phase 1-3 complete (API wrapper, test patterns, cost optimization). Phases 4-5 in progress (Eagle Advantage integration, validation).

---

## Architecture

### Layers

```
┌─────────────────────────────────────────┐
│  OptimizedTestRunner                    │  Phase 3: Batching, caching, smart waits
├─────────────────────────────────────────┤
│  Test Patterns                          │  Phase 2: LoginFlow, FormSubmission, etc
│  (test_patterns.py)                     │
├─────────────────────────────────────────┤
│  ComputerUseTester / ComputerUseSession │  Phase 1: API wrapper
│  (computer_use_client.py)               │
├─────────────────────────────────────────┤
│  Anthropic Computer Use API             │  (screenshot, click, type, scroll)
└─────────────────────────────────────────┘
```

### Files

- **computer_use_client.py** -- ComputerUseTester class, session management, rate limiting
- **test_patterns.py** -- Reusable patterns: LoginFlow, FormSubmission, Navigation, VisualRegression, AccessibilityCheck, DataExtraction, ErrorDetection, MultiStepFlow
- **optimization_layer.py** -- ScreenshotCache, ActionBatcher, SmartWait, CostProfiler, OptimizedTestRunner
- **.github/workflows/computer-use-e2e-tests.yml** -- CI/CD integration for GitHub Actions

---

## Usage

### Basic Setup

```python
from computer_use_client import ComputerUseTester
from test_patterns import LoginFlow, VisualRegression, AccessibilityCheck

# Initialize tester
tester = ComputerUseTester(api_key="sk-ant-...", model="claude-sonnet-4-20250514")

# Create a session
session = tester.create_session("test-session-1")

# Run a pattern
login = LoginFlow(tester, "test-session-1")
success = login.run(
    email="user@example.com",
    password="password123",
    expected_title="Dashboard"
)
print(f"Login successful: {success}")
```

### Pattern: Login Flow

```python
from test_patterns import LoginFlow

login = LoginFlow(tester, session_id)
success = login.run(
    email="user@example.com",
    password="password123",
    email_selector=None,  # Optional CSS selector
    password_selector=None,
    submit_selector=None,
    expected_title="Dashboard"
)
```

### Pattern: Form Submission

```python
from test_patterns import FormSubmission

form = FormSubmission(tester, session_id)
success = form.run(
    form_data={
        "name": "John Doe",
        "email": "john@example.com",
        "message": "Hello world"
    },
    submit_text="Send"
)
```

### Pattern: Visual Regression

```python
from test_patterns import VisualRegression, RegressionThreshold

regression = VisualRegression(tester, session_id)
result = regression.run(
    baseline_hash="abc123def456",  # From previous run
    threshold=RegressionThreshold.NORMAL  # 5% tolerance
)

print(f"Regression passed: {result.match}")
print(f"Pixel difference: {result.pixel_diff_percent}%")
```

### Pattern: Accessibility Check

```python
from test_patterns import AccessibilityCheck

a11y = AccessibilityCheck(tester, session_id)
results = a11y.run()

print(f"WCAG compliance: {results['passed']}")
print(f"Analysis: {results['analysis']}")
```

### Cost Profiling

```python
from optimization_layer import OptimizedTestRunner

runner = OptimizedTestRunner(tester)
success = runner.run_optimized_test(
    test_name="eagle-advantage-lead-scoring",
    steps=[
        {"action": "screenshot", "params": {"page_identifier": "login"}},
        {"action": "click", "params": {"x": 100, "y": 200}},
        {"action": "type", "params": {"text": "user@example.com"}},
        # ... more steps
    ],
    session_id="test-session-1",
    profile=True
)

report = runner.get_optimization_report()
print(f"Cost summary: {report['cost_summary']}")
print(f"Target (<1¢) met: {report['target_met']}")
```

---

## API Reference

### ComputerUseTester

**Methods:**

- `create_session(session_id: str) -> ComputerUseSession` -- Create a new session
- `get_session(session_id: str) -> Optional[ComputerUseSession]` -- Get existing session
- `close_session(session_id: str) -> None` -- Close session
- `run_action(session_id: str, action_type: str, **kwargs) -> ActionResult` -- Run action with rate limiting
- `get_session_summary(session_id: str) -> Dict` -- Get session action history and cost
- `close_all_sessions() -> None` -- Close all sessions

**Rate Limiting:** 20 actions/minute enforced automatically via RateLimiter.

### ComputerUseSession

**Actions:**

- `screenshot() -> ActionResult` -- Take screenshot
- `click(x: int, y: int) -> ActionResult` -- Click at coordinates
- `type_text(text: str, delay_ms: int = 50) -> ActionResult` -- Type text
- `scroll(direction: str = "down", amount: int = 3) -> ActionResult` -- Scroll page
- `wait(seconds: float = 1.0) -> ActionResult` -- Wait
- `analyze_screenshot(instruction: str) -> str` -- Use Claude vision to analyze current screenshot

### Test Patterns (test_patterns.py)

1. **LoginFlow** -- Email/password login with error detection
2. **FormSubmission** -- Fill and submit forms by label text
3. **Navigation** -- Click links and wait for page load
4. **VisualRegression** -- Compare before/after screenshots with tolerance
5. **AccessibilityCheck** -- WCAG 2.1 compliance analysis via vision
6. **DataExtraction** -- Extract structured data from page via vision
7. **ErrorDetection** -- Detect and validate error messages
8. **MultiStepFlow** -- Orchestrate complex user journeys

All patterns inherit from `TestPattern` base class with `.run()` method and `.results` logging.

### Optimization (optimization_layer.py)

- **ScreenshotCache** -- Cache screenshots by page identifier with TTL eviction
- **ActionBatcher** -- Batch up to 10 actions before invoking vision
- **SmartWait** -- Detect page load via screenshot analysis instead of hardcoded delays
- **CostProfiler** -- Profile cost metrics of tests
- **OptimizedTestRunner** -- Run tests with all optimizations enabled

---

## Cost Estimates

### Pricing (Claude 3.5 Sonnet)

- Vision call (screenshot analysis): $0.001 each
- Thinking/reasoning call (click/type/scroll/wait): $0.0001 each

### Example: 50-Action Test

**Without optimization:**
- 50 vision calls (1 per action): 50 × $0.001 = $0.05 (5¢)

**With optimization:**
- 5 batched vision calls (10 actions per call): 5 × $0.001 = $0.005 (0.5¢)
- 45 thinking calls (click/type/scroll/wait): 45 × $0.0001 = $0.0045 (0.45¢)
- **Total: ~0.9¢ per test** ✓ (under 1¢ target)

### Caching Benefit

If 60% of tests revisit same pages:
- Cache hits avoid vision calls entirely
- 30 actions cached × $0.001 saved = $0.03 saved per test

---

## Known Limitations & Workarounds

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

## Security & Best Practices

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

## Troubleshooting

### Test Hangs (Rate Limit)

**Symptom:** Test hangs, then proceeds slowly.

**Cause:** Rate limit (20 actions/min) reached.

**Fix:** Built-in RateLimiter automatically handles this. Increase batch size to reduce vision calls.

### Vision API Errors

**Symptom:** `APIError: vision processing failed`

**Cause:** Screenshot too small, malformed, or Claude unable to understand UI.

**Fix:** Ensure screenshot is at least 500×500 pixels. Fall back to coordinates-based interaction.

### Cache Misses Increasing Cost

**Symptom:** Cost per test > 1¢

**Cause:** Low cache hit rate or many unique pages.

**Fix:** Increase cache TTL and size. Review test steps for unnecessary navigation.

### Multi-Step Flows Timing Out

**Symptom:** `Timeout after 10s` from SmartWait.

**Cause:** Page takes longer to load.

**Fix:** Increase timeout or use explicit wait:

```python
smart_wait = SmartWait(tester, session_id, timeout_seconds=30.0)
```

---

## Roadmap

### Phase 4: Eagle Advantage Integration (Days 11-15)
- [ ] Create test suite for lead scoring flow
- [ ] Login → view lead → assess quality → apply filters
- [ ] Contact form submission test
- [ ] Visual regression baseline setup
- [ ] GitHub Actions CI/CD integration

### Phase 5: Testing & Validation (Days 16-21)
- [ ] Run test suite 10× across environments
- [ ] Measure: success rate (target >95%), cost, latency
- [ ] False positive analysis on visual regression
- [ ] Performance benchmark report
- [ ] Deployment guide and handoff docs

---

## Dependencies

```
anthropic>=0.28.0
```

Install:

```bash
pip install anthropic
```

---

## Debugging

### Enable logging

```python
import logging

logging.basicConfig(level=logging.DEBUG)
```

### Inspect action history

```python
summary = tester.get_session_summary(session_id)
for action in summary["actions"]:
    print(f"{action['action_type']}: {action['success']} ({action['duration_ms']}ms)")
```

### Check costs

```python
summary = tester.get_session_summary(session_id)
print(f"Cost: ${summary['cost']['estimated_cost_usd']:.4f}")
```

---

## References

- Anthropic Computer Use: https://docs.anthropic.com/en/docs/build-a-system/computer-use
- Claude Sonnet 4: https://docs.anthropic.com/en/docs/about/models/claude-3-5-sonnet
- WCAG 2.1: https://www.w3.org/WAI/WCAG21/quickref/

---

## Support

For issues or questions, open an issue in the workspace GitHub issues or contact the development team.

**Author:** Subagent OPP #3  
**Last Updated:** 2026-04-25  
**Status:** Phase 3 complete, Phase 4-5 in progress

---

## See Also (Cross-References)

**End-to-end computer use and automation:**
- [[skills/browser-harness/SKILL.md]] -- browser harness patterns
- [[skills/playwright/SKILL.md]] -- browser automation foundation
