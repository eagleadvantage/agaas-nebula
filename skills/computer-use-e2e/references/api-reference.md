# API Reference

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
