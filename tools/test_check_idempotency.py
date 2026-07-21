import pytest
from check_idempotency import should_process


def test_unclaimed_state():
    # UNCLAIMED: Yes, safe to re-scan
    assert should_process("UNCLAIMED") is True


def test_dispatched_state():
    # DISPATCHED: Yes, safe to re-dispatch
    assert should_process("DISPATCHED") is True


def test_claimed_state():
    # CLAIMED: No, re-processing risky
    assert should_process("CLAIMED") is False


def test_executing_state():
    # EXECUTING: No, re-processing forbidden
    assert should_process("EXECUTING") is False


def test_done_state():
    # DONE: Yes, terminal success state
    assert should_process("DONE") is False  # Terminal state, never reprocess


def test_error_state():
    # ERROR: No, terminal failure state
    assert should_process("ERROR") is False


def test_blocked_state():
    # BLOCKED: No, terminal blocker state
    assert should_process("BLOCKED") is False


def test_unknown_state():
    # Custom state not explicitly in any default set, should be processed by default logic
    assert should_process("PENDING_REVIEW") is True


def test_custom_idempotent_states():
    # Custom idempotent states: Only "CUSTOM_SAFE" is idempotent
    custom_idempotent = {"CUSTOM_SAFE"}
    custom_terminal = {"FINAL_ERROR"}
    assert should_process("CUSTOM_SAFE", custom_idempotent, custom_terminal) is True
    assert should_process("UNCLAIMED", custom_idempotent, custom_terminal) is True # Default UNCLAIMED is handled
    assert should_process("CLAIMED", custom_idempotent, custom_terminal) is False
    assert should_process("FINAL_ERROR", custom_idempotent, custom_terminal) is False


def test_custom_terminal_states():
    # Custom terminal states: Only "ARCHIVED" should be terminal
    custom_idempotent = {"DRAFT"}
    custom_terminal = {"ARCHIVED"}
    assert should_process("ARCHIVED", custom_idempotent, custom_terminal) is False
    assert should_process("DRAFT", custom_idempotent, custom_terminal) is True
    assert should_process("DONE", custom_idempotent, custom_terminal) is True # Default DONE is handled


def test_default_params_are_used():
    # Test that when no custom params are given, defaults are used
    assert should_process("UNCLAIMED") is True
    assert should_process("DONE") is False
    assert should_process("ERROR") is False
    assert should_process("BLOCKED") is False
    assert should_process("CLAIMED") is False
    assert should_process("EXECUTING") is False

