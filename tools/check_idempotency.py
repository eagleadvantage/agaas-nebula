"""
check_idempotency.py -- Idempotency guard for EPIC processing.

This module provides a function to determine if an EPIC should be processed
based on its current state and defined idempotency rules.

References:
  - ../../docs/ORCHESTRATOR_STATE_MACHINE.md (Section 5: Idempotency Matrix)
"""

def should_process(state, idempotent_states=None, terminal_states=None):
    """
    Determines if an EPIC should be processed based on its current state.

    Args:
        state (str): The current state of the EPIC (e.g., UNCLAIMED, DISPATCHED, CLAIMED).
        idempotent_states (set): States where re-processing is safe.
                                 Defaults to {UNCLAIMED, DISPATCHED, DONE}.
        terminal_states (set): States where processing should never occur (final states).
                               Defaults to {DONE, ERROR, BLOCKED}.

    Returns:
        bool: True if the EPIC should be processed, False otherwise.

    Logic based on STATE_MACHINE.md (Section 5: Idempotency Matrix):
    * If state is in terminal_states: return False (never reprocess)
    * If state is in idempotent_states: return True (safe to reprocess)
    * If state is in {CLAIMED, EXECUTING}: return False (dangerous to reprocess)
    * Otherwise: return True
    """
    if idempotent_states is None:
        idempotent_states = {"UNCLAIMED", "DISPATCHED", "DONE"}
    if terminal_states is None:
        terminal_states = {"DONE", "ERROR", "BLOCKED"}

    if state in terminal_states:
        return False
    if state in idempotent_states:
        return True
    if state in {"CLAIMED", "EXECUTING"}:
        return False
    # If a state is neither terminal, idempotent, claimed, nor executing, we assume it's
    # an unknown or intermediate state not explicitly covered, and it should be processed
    # to move it forward or re-evaluate. This acts as a safe default.
    return True
