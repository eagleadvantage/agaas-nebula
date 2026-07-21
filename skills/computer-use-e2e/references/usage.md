# Usage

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
