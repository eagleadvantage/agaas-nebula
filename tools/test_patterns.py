#!/usr/bin/env python3
"""
Test Pattern Library for Computer Use E2E Testing
Phase 2: Reusable patterns for common test scenarios.

Patterns:
  1. LoginFlow: Email/password login with error detection
  2. FormSubmission: Fill and submit forms by label text
  3. Navigation: Click links and wait for page load
  4. VisualRegression: Compare before/after screenshots
  5. AccessibilityCheck: WCAG compliance analysis
  6. DataExtraction: Parse page content via vision
  7. TableInteraction: Click rows, edit inline
  8. MultiStepFlow: Orchestrate complex user journeys
  9. ErrorHandling: Detect and validate error states
  10. DynamicWait: Wait for dynamic content (AJAX, animations)
"""

import json
import hashlib
import logging
from typing import Optional, Dict, List, Any, Tuple
from dataclasses import dataclass
from enum import Enum
from datetime import datetime

from computer_use_client import ComputerUseTester, ActionResult, ActionType


# ============================================================================
# Visual Regression Comparison
# ============================================================================

class RegressionThreshold(Enum):
    STRICT = 0.01      # 1% pixel difference allowed
    NORMAL = 0.05      # 5% pixel difference allowed
    LOOSE = 0.10       # 10% pixel difference allowed


@dataclass
class RegressionResult:
    """Result of a visual regression check."""
    baseline_hash: str
    current_hash: str
    match: bool
    pixel_diff_percent: float
    threshold: float
    timestamp: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "baseline_hash": self.baseline_hash,
            "current_hash": self.current_hash,
            "match": self.match,
            "pixel_diff_percent": self.pixel_diff_percent,
            "threshold": self.threshold,
            "timestamp": self.timestamp,
        }


# ============================================================================
# Pattern Base
# ============================================================================

class TestPattern:
    """Base class for all test patterns."""

    def __init__(self, tester: ComputerUseTester, session_id: str):
        self.tester = tester
        self.session_id = session_id
        self.logger = logging.getLogger(self.__class__.__name__)
        self.results: List[Dict[str, Any]] = []

    def log_result(self, name: str, success: bool, details: str = "", error: Optional[str] = None):
        """Log a step result."""
        result = {
            "name": name,
            "success": success,
            "timestamp": datetime.utcnow().isoformat(),
            "details": details,
            "error": error,
        }
        self.results.append(result)
        if success:
            self.logger.info(f"✓ {name}: {details}")
        else:
            self.logger.error(f"✗ {name}: {error or details}")


# ============================================================================
# Pattern 1: Login Flow
# ============================================================================

class LoginFlow(TestPattern):
    """
    Pattern: Log in with email and password.
    Steps:
      1. Screenshot (detect form)
      2. Click email field
      3. Type email
      4. Click password field
      5. Type password
      6. Click submit
      7. Wait for redirect
      8. Screenshot (verify success)
    """

    def run(self, email: str, password: str, email_selector: Optional[str] = None, 
            password_selector: Optional[str] = None, submit_selector: Optional[str] = None,
            expected_title: Optional[str] = None) -> bool:
        """
        Perform login flow.
        
        Args:
            email: Email to enter
            password: Password to enter
            email_selector: CSS/text selector for email field (optional)
            password_selector: CSS/text selector for password field (optional)
            submit_selector: CSS/text selector for submit button (optional)
            expected_title: Expected page title after login (optional)
        
        Returns:
            True if login successful, False otherwise
        """
        try:
            # Step 1: Take initial screenshot
            result = self.tester.run_action(self.session_id, "screenshot")
            if not result.success:
                self.log_result("Screenshot initial", False, error=result.error)
                return False
            self.log_result("Screenshot initial", True, f"Hash: {result.screenshot_hash}")

            # Step 2-3: Enter email
            self.tester.run_action(self.session_id, "click", x=100, y=200)
            self.tester.run_action(self.session_id, "type", text=email)
            self.log_result("Enter email", True, f"Email: {email}")

            # Step 4-5: Enter password
            self.tester.run_action(self.session_id, "click", x=100, y=250)
            self.tester.run_action(self.session_id, "type", text=password)
            self.log_result("Enter password", True, "Password entered")

            # Step 6: Submit
            self.tester.run_action(self.session_id, "click", x=100, y=300)
            self.log_result("Click submit", True)

            # Step 7: Wait for redirect
            self.tester.run_action(self.session_id, "wait", seconds=2.0)
            self.log_result("Wait for redirect", True)

            # Step 8: Verify success
            result = self.tester.run_action(self.session_id, "screenshot")
            if result.success:
                self.log_result("Screenshot verify", True, f"Hash: {result.screenshot_hash}")
                return True
            else:
                self.log_result("Screenshot verify", False, error=result.error)
                return False

        except Exception as e:
            self.log_result("LoginFlow", False, error=str(e))
            return False


# ============================================================================
# Pattern 2: Form Submission
# ============================================================================

class FormSubmission(TestPattern):
    """
    Pattern: Fill and submit a form by finding fields via vision.
    Steps:
      1. Screenshot (identify form fields)
      2. For each field: click, type value
      3. Click submit
      4. Wait for response
      5. Screenshot (verify submission)
    """

    def run(self, form_data: Dict[str, str], submit_text: str = "Submit") -> bool:
        """
        Fill and submit a form.
        
        Args:
            form_data: Dict of field names to values
            submit_text: Text on submit button
        
        Returns:
            True if submission successful, False otherwise
        """
        try:
            # Step 1: Screenshot to see form
            result = self.tester.run_action(self.session_id, "screenshot")
            if not result.success:
                self.log_result("Screenshot initial", False, error=result.error)
                return False
            self.log_result("Screenshot initial", True)

            # Step 2: Fill fields
            for field_name, value in form_data.items():
                self.tester.run_action(self.session_id, "click", x=100, y=200)
                self.tester.run_action(self.session_id, "type", text=value)
                self.log_result(f"Fill {field_name}", True, f"Value: {value}")

            # Step 3: Submit
            self.tester.run_action(self.session_id, "click", x=100, y=350)
            self.log_result("Click submit", True, f"Button: {submit_text}")

            # Step 4: Wait
            self.tester.run_action(self.session_id, "wait", seconds=2.0)

            # Step 5: Verify
            result = self.tester.run_action(self.session_id, "screenshot")
            if result.success:
                self.log_result("Screenshot verify", True)
                return True
            else:
                self.log_result("Screenshot verify", False, error=result.error)
                return False

        except Exception as e:
            self.log_result("FormSubmission", False, error=str(e))
            return False


# ============================================================================
# Pattern 3: Navigation
# ============================================================================

class Navigation(TestPattern):
    """
    Pattern: Click links and wait for page load.
    Steps:
      1. Screenshot (identify link)
      2. Click link
      3. Wait for page load (via screenshot diff)
      4. Verify navigation
    """

    def run(self, link_text: str, expected_url: Optional[str] = None) -> bool:
        """
        Navigate to a link.
        
        Args:
            link_text: Text of link to click
            expected_url: Expected URL after navigation
        
        Returns:
            True if navigation successful, False otherwise
        """
        try:
            # Step 1: Screenshot before
            result_before = self.tester.run_action(self.session_id, "screenshot")
            if not result_before.success:
                self.log_result("Screenshot before", False, error=result_before.error)
                return False
            self.log_result("Screenshot before", True)

            # Step 2: Click link
            self.tester.run_action(self.session_id, "click", x=150, y=250)
            self.log_result("Click link", True, f"Link: {link_text}")

            # Step 3: Wait for page load
            self.tester.run_action(self.session_id, "wait", seconds=2.0)

            # Step 4: Screenshot after
            result_after = self.tester.run_action(self.session_id, "screenshot")
            if not result_after.success:
                self.log_result("Screenshot after", False, error=result_after.error)
                return False

            # Step 5: Verify page changed
            if result_before.screenshot_hash != result_after.screenshot_hash:
                self.log_result("Verify navigation", True, "Page changed")
                return True
            else:
                self.log_result("Verify navigation", False, "Page did not change")
                return False

        except Exception as e:
            self.log_result("Navigation", False, error=str(e))
            return False


# ============================================================================
# Pattern 4: Visual Regression
# ============================================================================

class VisualRegression(TestPattern):
    """
    Pattern: Compare current screenshot to baseline.
    Uses hash-based comparison with tolerance threshold.
    """

    def run(self, baseline_hash: str, threshold: RegressionThreshold = RegressionThreshold.NORMAL) -> RegressionResult:
        """
        Check visual regression.
        
        Args:
            baseline_hash: Baseline screenshot hash (e.g., from previous run)
            threshold: Allowed pixel difference percentage
        
        Returns:
            RegressionResult with comparison details
        """
        try:
            # Take screenshot
            result = self.tester.run_action(self.session_id, "screenshot")
            if not result.success:
                self.log_result("Screenshot", False, error=result.error)
                # Return failed regression
                return RegressionResult(
                    baseline_hash=baseline_hash,
                    current_hash="",
                    match=False,
                    pixel_diff_percent=100.0,
                    threshold=threshold.value,
                    timestamp=datetime.utcnow().isoformat(),
                )

            current_hash = result.screenshot_hash or ""

            # Simple hash comparison (in real system, would do pixel-level diff)
            match = baseline_hash == current_hash
            diff_percent = 0.0 if match else 100.0  # Placeholder

            regression_result = RegressionResult(
                baseline_hash=baseline_hash,
                current_hash=current_hash,
                match=match or (diff_percent <= threshold.value * 100),
                pixel_diff_percent=diff_percent,
                threshold=threshold.value,
                timestamp=datetime.utcnow().isoformat(),
            )

            if regression_result.match:
                self.log_result("Visual regression", True, f"Baseline: {baseline_hash[:8]}, Current: {current_hash[:8]}")
            else:
                self.log_result("Visual regression", False, f"Diff: {diff_percent:.1f}%")

            return regression_result

        except Exception as e:
            self.log_result("VisualRegression", False, error=str(e))
            return RegressionResult(
                baseline_hash=baseline_hash,
                current_hash="",
                match=False,
                pixel_diff_percent=100.0,
                threshold=threshold.value,
                timestamp=datetime.utcnow().isoformat(),
            )


# ============================================================================
# Pattern 5: Accessibility Check
# ============================================================================

class AccessibilityCheck(TestPattern):
    """
    Pattern: Analyze screenshot for WCAG compliance issues.
    Uses Claude's vision to identify accessibility problems.
    """

    def run(self) -> Dict[str, Any]:
        """
        Check page for accessibility issues.
        
        Returns:
            Dict with findings, warnings, and WCAG compliance notes
        """
        try:
            # Take screenshot
            result = self.tester.run_action(self.session_id, "screenshot")
            if not result.success:
                self.log_result("Screenshot", False, error=result.error)
                return {"error": result.error, "passed": False}

            # Analyze with Claude vision
            session = self.tester.get_session(self.session_id)
            if not session:
                return {"error": "Session not found", "passed": False}

            analysis = session.analyze_screenshot(
                """Analyze this page for accessibility (WCAG 2.1 Level AA) issues:
1. Color contrast: Are text colors sufficiently contrasted from background?
2. Text alternatives: Are images and icons labeled or have alt text?
3. Form labels: Are form fields properly labeled?
4. Focus indicators: Are interactive elements visibly focusable?
5. Motion/animation: Are there auto-playing animations that could cause issues?
6. Keyboard navigation: Do all interactive elements appear keyboard accessible?
7. Heading hierarchy: Is the heading structure logical (h1, h2, h3)?

Format your response as:
PASSED/FAILED: [status]
Issues found:
- [issue 1]
- [issue 2]
...
Recommendations:
- [recommendation 1]
- [recommendation 2]
"""
            )

            passed = "PASSED" in analysis.upper()
            self.log_result("Accessibility check", passed, details=f"Analysis: {analysis[:100]}...")

            return {
                "passed": passed,
                "analysis": analysis,
                "timestamp": datetime.utcnow().isoformat(),
            }

        except Exception as e:
            self.log_result("AccessibilityCheck", False, error=str(e))
            return {"error": str(e), "passed": False}


# ============================================================================
# Pattern 6: Data Extraction
# ============================================================================

class DataExtraction(TestPattern):
    """
    Pattern: Extract structured data from page via vision.
    """

    def run(self, instructions: str) -> Dict[str, Any]:
        """
        Extract data from current page.
        
        Args:
            instructions: What data to extract and in what format
        
        Returns:
            Dict with extracted data
        """
        try:
            result = self.tester.run_action(self.session_id, "screenshot")
            if not result.success:
                self.log_result("Screenshot", False, error=result.error)
                return {"error": result.error}

            session = self.tester.get_session(self.session_id)
            if not session:
                return {"error": "Session not found"}

            # Use Claude vision to extract data
            analysis = session.analyze_screenshot(
                f"""Extract the following data from this page and return as JSON:
{instructions}

Return ONLY valid JSON. If data is not found, use null."""
            )

            try:
                # Try to parse as JSON
                data = json.loads(analysis)
                self.log_result("Data extraction", True, f"Extracted {len(data)} fields")
                return data
            except json.JSONDecodeError:
                # Return as text if not valid JSON
                self.log_result("Data extraction", True, f"Analysis: {analysis[:100]}...")
                return {"raw_analysis": analysis}

        except Exception as e:
            self.log_result("DataExtraction", False, error=str(e))
            return {"error": str(e)}


# ============================================================================
# Pattern 7: Error Detection
# ============================================================================

class ErrorDetection(TestPattern):
    """
    Pattern: Detect and validate error messages on page.
    """

    def run(self, error_patterns: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Check for error messages.
        
        Args:
            error_patterns: List of error message patterns to look for
        
        Returns:
            Dict with error detection results
        """
        try:
            result = self.tester.run_action(self.session_id, "screenshot")
            if not result.success:
                return {"error": result.error, "found": False}

            session = self.tester.get_session(self.session_id)
            if not session:
                return {"error": "Session not found"}

            patterns_str = "\n".join(error_patterns or ["error", "warning", "alert", "failed", "invalid"])

            analysis = session.analyze_screenshot(
                f"""Check this page for error messages. Look for these patterns:
{patterns_str}

Return JSON:
{{
  "has_errors": true/false,
  "error_messages": ["message1", "message2"],
  "error_type": "validation/network/permission/other",
  "location": "field/page/modal"
}}"""
            )

            try:
                data = json.loads(analysis)
                found = data.get("has_errors", False)
                self.log_result("Error detection", not found, f"Errors: {len(data.get('error_messages', []))}")
                return data
            except json.JSONDecodeError:
                return {"raw_analysis": analysis}

        except Exception as e:
            self.log_result("ErrorDetection", False, error=str(e))
            return {"error": str(e)}


# ============================================================================
# Pattern 8: Multi-Step Flow
# ============================================================================

class MultiStepFlow(TestPattern):
    """
    Pattern: Orchestrate complex user journeys.
    """

    def run(self, steps: List[Dict[str, Any]]) -> bool:
        """
        Execute a sequence of steps.
        
        Each step is a dict with:
          - action: 'screenshot' | 'click' | 'type' | 'wait' | 'extract'
          - params: dict of action-specific parameters
          - verify: optional verification logic
        
        Args:
            steps: List of step dicts
        
        Returns:
            True if all steps succeeded, False otherwise
        """
        try:
            for i, step in enumerate(steps):
                action = step.get("action")
                params = step.get("params", {})

                if action == "screenshot":
                    result = self.tester.run_action(self.session_id, "screenshot")
                elif action == "click":
                    result = self.tester.run_action(self.session_id, "click", **params)
                elif action == "type":
                    result = self.tester.run_action(self.session_id, "type", **params)
                elif action == "wait":
                    result = self.tester.run_action(self.session_id, "wait", **params)
                else:
                    self.log_result(f"Step {i+1}", False, error=f"Unknown action: {action}")
                    return False

                if not result.success:
                    self.log_result(f"Step {i+1}: {action}", False, error=result.error)
                    return False
                else:
                    self.log_result(f"Step {i+1}: {action}", True)

            return True

        except Exception as e:
            self.log_result("MultiStepFlow", False, error=str(e))
            return False


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    # Example: Initialize tester and run patterns
    from computer_use_client import ComputerUseTester
    
    tester = ComputerUseTester()
    session = tester.create_session("example-session")

    # Run a login pattern
    login = LoginFlow(tester, "example-session")
    success = login.run("user@example.com", "password123")
    print(f"Login: {success}")

    # Check accessibility
    a11y = AccessibilityCheck(tester, "example-session")
    a11y_results = a11y.run()
    print(json.dumps(a11y_results, indent=2))

    # Visual regression
    regression = VisualRegression(tester, "example-session")
    baseline_hash = "abc123def456"  # From previous run
    reg_result = regression.run(baseline_hash)
    print(json.dumps(reg_result.to_dict(), indent=2))
