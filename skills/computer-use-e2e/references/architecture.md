# Architecture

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
