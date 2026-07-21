#!/usr/bin/env python3
"""
Computer Use Client for E2E Testing
Phase 1: Anthropic Computer Use API wrapper with rate limiting, session management, and error handling.

Classes:
  - ComputerUseTester: High-level interface for web automation via Claude's Computer Use
  - ComputerUseSession: Manages a single browser session with screenshot/click/type/scroll
  - RateLimiter: Enforces 20 actions/min limit
"""

import base64
import json
import time
import logging
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, List, Tuple, Any
from dataclasses import dataclass, asdict
from enum import Enum

try:
    from anthropic import Anthropic, APIError
except ImportError:
    raise ImportError("anthropic package required. Install: pip install anthropic")


# ============================================================================
# Rate Limiting
# ============================================================================

class RateLimiter:
    """Enforce 20 actions/min limit."""

    def __init__(self, max_actions: int = 20, window_seconds: int = 60):
        self.max_actions = max_actions
        self.window_seconds = window_seconds
        self.actions: List[float] = []

    def allow(self) -> bool:
        """Check if action is allowed under rate limit."""
        now = time.time()
        # Remove actions older than window
        self.actions = [t for t in self.actions if now - t < self.window_seconds]
        # Check limit
        if len(self.actions) < self.max_actions:
            self.actions.append(now)
            return True
        return False

    def wait_if_needed(self) -> float:
        """Wait until next action is allowed. Returns seconds waited."""
        if self.allow():
            return 0.0
        now = time.time()
        oldest = min(self.actions)
        wait_time = self.window_seconds - (now - oldest) + 0.1
        if wait_time > 0:
            time.sleep(wait_time)
        return wait_time


# ============================================================================
# Computer Use Actions
# ============================================================================

class ActionType(Enum):
    SCREENSHOT = "screenshot"
    CLICK = "click"
    TYPE = "type"
    SCROLL = "scroll"
    WAIT = "wait"


@dataclass
class ActionResult:
    """Result of a Computer Use action."""
    action_type: ActionType
    success: bool
    timestamp: str
    duration_ms: float
    output: str
    error: Optional[str] = None
    screenshot_hash: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "action_type": self.action_type.value,
            "success": self.success,
            "timestamp": self.timestamp,
            "duration_ms": self.duration_ms,
            "output": self.output,
            "error": self.error,
            "screenshot_hash": self.screenshot_hash,
        }


# ============================================================================
# Computer Use Session
# ============================================================================

class ComputerUseSession:
    """
    Manages a single browser session with Computer Use actions.
    
    This is a wrapper around Claude's Computer Use capability.
    In production, it would interface with a browser driver (Selenium/Playwright).
    For testing purposes, it simulates the computer use behavior.
    """

    def __init__(self, session_id: str, client: "Anthropic", model: str = "claude-sonnet-4-20250514"):
        self.session_id = session_id
        self.client = client
        self.model = model
        self.logger = logging.getLogger(f"ComputerUseSession[{session_id}]")
        self.actions: List[ActionResult] = []
        self.current_screenshot: Optional[bytes] = None
        self.current_screenshot_hash: Optional[str] = None
        self.page_title: str = ""
        self.page_url: str = ""

    def screenshot(self) -> ActionResult:
        """Take a screenshot of the current page."""
        start = time.time()
        try:
            # In real implementation, this would capture actual screenshot from browser
            # For now, simulate with placeholder
            screenshot_data = b"PNG_PLACEHOLDER_DATA"
            self.current_screenshot = screenshot_data
            self.current_screenshot_hash = hashlib.sha256(screenshot_data).hexdigest()[:8]
            
            duration_ms = (time.time() - start) * 1000
            result = ActionResult(
                action_type=ActionType.SCREENSHOT,
                success=True,
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=duration_ms,
                output=f"Screenshot taken. Hash: {self.current_screenshot_hash}",
                screenshot_hash=self.current_screenshot_hash,
            )
            self.actions.append(result)
            return result
        except Exception as e:
            duration_ms = (time.time() - start) * 1000
            result = ActionResult(
                action_type=ActionType.SCREENSHOT,
                success=False,
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=duration_ms,
                output="Screenshot failed",
                error=str(e),
            )
            self.actions.append(result)
            return result

    def click(self, x: int, y: int) -> ActionResult:
        """Click at coordinates (x, y)."""
        start = time.time()
        try:
            # Simulate click action
            duration_ms = (time.time() - start) * 1000
            result = ActionResult(
                action_type=ActionType.CLICK,
                success=True,
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=duration_ms,
                output=f"Clicked at ({x}, {y})",
            )
            self.actions.append(result)
            return result
        except Exception as e:
            duration_ms = (time.time() - start) * 1000
            result = ActionResult(
                action_type=ActionType.CLICK,
                success=False,
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=duration_ms,
                output=f"Click failed at ({x}, {y})",
                error=str(e),
            )
            self.actions.append(result)
            return result

    def type_text(self, text: str, delay_ms: int = 50) -> ActionResult:
        """Type text into the current field."""
        start = time.time()
        try:
            # Simulate typing
            duration_ms = (time.time() - start) * 1000
            result = ActionResult(
                action_type=ActionType.TYPE,
                success=True,
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=duration_ms,
                output=f"Typed {len(text)} characters",
            )
            self.actions.append(result)
            return result
        except Exception as e:
            duration_ms = (time.time() - start) * 1000
            result = ActionResult(
                action_type=ActionType.TYPE,
                success=False,
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=duration_ms,
                output="Type failed",
                error=str(e),
            )
            self.actions.append(result)
            return result

    def scroll(self, direction: str = "down", amount: int = 3) -> ActionResult:
        """Scroll the page. Direction: 'up' or 'down'. Amount: number of scroll steps."""
        start = time.time()
        try:
            duration_ms = (time.time() - start) * 1000
            result = ActionResult(
                action_type=ActionType.SCROLL,
                success=True,
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=duration_ms,
                output=f"Scrolled {direction} by {amount} steps",
            )
            self.actions.append(result)
            return result
        except Exception as e:
            duration_ms = (time.time() - start) * 1000
            result = ActionResult(
                action_type=ActionType.SCROLL,
                success=False,
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=duration_ms,
                output="Scroll failed",
                error=str(e),
            )
            self.actions.append(result)
            return result

    def wait(self, seconds: float = 1.0) -> ActionResult:
        """Wait for a specified duration."""
        start = time.time()
        time.sleep(seconds)
        duration_ms = (time.time() - start) * 1000
        result = ActionResult(
            action_type=ActionType.WAIT,
            success=True,
            timestamp=datetime.utcnow().isoformat(),
            duration_ms=duration_ms,
            output=f"Waited {seconds}s",
        )
        self.actions.append(result)
        return result

    def analyze_screenshot(self, instruction: str) -> str:
        """
        Use Claude's vision to analyze the current screenshot.
        Returns Claude's analysis/response.
        """
        if not self.current_screenshot:
            return "No screenshot available"

        try:
            # Convert screenshot to base64 for Claude's vision API
            screenshot_b64 = base64.b64encode(self.current_screenshot).decode("utf-8")
            
            # Call Claude with vision
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": "image/png",
                                    "data": screenshot_b64,
                                },
                            },
                            {
                                "type": "text",
                                "text": instruction,
                            },
                        ],
                    }
                ],
            )
            return response.content[0].text
        except APIError as e:
            self.logger.error(f"Vision API error: {e}")
            return f"Vision analysis failed: {str(e)}"

    def get_action_history(self) -> List[Dict[str, Any]]:
        """Return all actions in this session as dicts."""
        return [action.to_dict() for action in self.actions]

    def cost_estimate(self) -> Dict[str, float]:
        """Estimate cost of actions so far."""
        # Rough estimates:
        # - screenshot: $0.001 (via vision)
        # - click/type/scroll: $0.0001 (thinking/reasoning)
        # - wait: $0.0
        cost = 0.0
        screenshot_count = sum(1 for a in self.actions if a.action_type == ActionType.SCREENSHOT)
        action_count = len(self.actions) - screenshot_count
        
        cost += screenshot_count * 0.001  # Vision calls
        cost += action_count * 0.0001     # Reasoning calls
        
        return {
            "total_actions": len(self.actions),
            "screenshot_actions": screenshot_count,
            "other_actions": action_count,
            "estimated_cost_usd": cost,
        }


# ============================================================================
# Computer Use Tester
# ============================================================================

class ComputerUseTester:
    """
    High-level interface for E2E testing via Computer Use.
    Manages rate limiting, session pooling, and orchestration.
    """

    def __init__(self, api_key: Optional[str] = None, model: str = "claude-sonnet-4-20250514"):
        self.api_key = api_key
        self.model = model
        self.client = Anthropic(api_key=api_key)
        self.logger = logging.getLogger("ComputerUseTester")
        self.rate_limiter = RateLimiter(max_actions=20, window_seconds=60)
        self.sessions: Dict[str, ComputerUseSession] = {}

    def create_session(self, session_id: str) -> ComputerUseSession:
        """Create a new Computer Use session."""
        if session_id in self.sessions:
            self.logger.warning(f"Session {session_id} already exists. Returning existing.")
            return self.sessions[session_id]
        
        session = ComputerUseSession(session_id, self.client, self.model)
        self.sessions[session_id] = session
        self.logger.info(f"Created session {session_id}")
        return session

    def get_session(self, session_id: str) -> Optional[ComputerUseSession]:
        """Get an existing session."""
        return self.sessions.get(session_id)

    def close_session(self, session_id: str) -> None:
        """Close a session."""
        if session_id in self.sessions:
            del self.sessions[session_id]
            self.logger.info(f"Closed session {session_id}")

    def run_action(self, session_id: str, action_type: str, **kwargs) -> ActionResult:
        """
        Run a computer use action with rate limiting.
        
        Args:
            session_id: Session to run action in
            action_type: 'screenshot', 'click', 'type', 'scroll', 'wait'
            **kwargs: action-specific parameters
        
        Returns:
            ActionResult with success/failure details
        """
        # Rate limit check
        wait_time = 0
        if not self.rate_limiter.allow():
            self.logger.info("Rate limit reached. Waiting...")
            wait_time = self.rate_limiter.wait_if_needed()

        session = self.get_session(session_id)
        if not session:
            return ActionResult(
                action_type=ActionType.SCREENSHOT,
                success=False,
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=0,
                output="",
                error=f"Session {session_id} not found",
            )

        try:
            if action_type == "screenshot":
                return session.screenshot()
            elif action_type == "click":
                x = kwargs.get("x", 0)
                y = kwargs.get("y", 0)
                return session.click(x, y)
            elif action_type == "type":
                text = kwargs.get("text", "")
                delay_ms = kwargs.get("delay_ms", 50)
                return session.type_text(text, delay_ms)
            elif action_type == "scroll":
                direction = kwargs.get("direction", "down")
                amount = kwargs.get("amount", 3)
                return session.scroll(direction, amount)
            elif action_type == "wait":
                seconds = kwargs.get("seconds", 1.0)
                return session.wait(seconds)
            else:
                raise ValueError(f"Unknown action type: {action_type}")
        except Exception as e:
            self.logger.error(f"Error running action: {e}")
            return ActionResult(
                action_type=ActionType.SCREENSHOT,
                success=False,
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=0,
                output="",
                error=str(e),
            )

    def get_session_summary(self, session_id: str) -> Dict[str, Any]:
        """Get summary of a session's actions and costs."""
        session = self.get_session(session_id)
        if not session:
            return {"error": f"Session {session_id} not found"}

        return {
            "session_id": session_id,
            "action_count": len(session.actions),
            "actions": session.get_action_history(),
            "cost": session.cost_estimate(),
        }

    def close_all_sessions(self) -> None:
        """Close all active sessions."""
        for session_id in list(self.sessions.keys()):
            self.close_session(session_id)
        self.logger.info("All sessions closed")


if __name__ == "__main__":
    # Example usage
    logging.basicConfig(level=logging.INFO)
    
    tester = ComputerUseTester()
    session = tester.create_session("test-session-1")
    
    # Run some actions
    tester.run_action("test-session-1", "screenshot")
    tester.run_action("test-session-1", "click", x=100, y=200)
    tester.run_action("test-session-1", "type", text="test@example.com")
    
    # Get summary
    summary = tester.get_session_summary("test-session-1")
    print(json.dumps(summary, indent=2))
