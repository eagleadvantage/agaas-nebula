---
name: tdd
description: >-
  Test-Driven Development (TDD) loop. Use when writing new code or modifying
  existing logic to ensure correctness and prevent regressions.
version: 1.0.0
author: ASA
trigger-phrases:
  - "tdd"
---

# Test-Driven Development (TDD)

Follow the strict Red-Green-Refactor loop:

1. **Red (Write a Failing Test):** Write a test that defines the desired behavior. Run the test and verify that it fails (because the behavior is not yet implemented).
2. **Green (Make it Pass):** Write the minimum amount of code necessary to make the test pass. Do not over-engineer or add features not covered by the test.
3. **Refactor (Improve Code):** Once the test passes, refactor the code to improve its structure, readability, and performance without changing its behavior. Ensure all tests still pass after refactoring.

Repeat this loop for every new feature or modification.
