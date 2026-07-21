"""VLM preflight check for rag-anything.

Purpose: Before any code sets enable_vlm=True on an rag-anything query, call
assert_vlm_ready() to fail loud if the vision model is not configured. Prevents
the silent-degrade footgun where enable_vlm=True returns text-only answers
because no vision_model_func was wired up.

Usage inside an agent:

    from skills.rag_anything.references.vlm_preflight import assert_vlm_ready

    # At config time:
    vision_model_func = build_vision_func()  # agent decides
    assert_vlm_ready(rag, vision_model_func)

    # Or just before an enable_vlm=True query:
    assert_vlm_ready(rag)   # raises if not wired

This is a guardrail, not a feature. Keep it strict.
"""

from __future__ import annotations

import os
from typing import Any, Callable, Optional


class VLMNotConfiguredError(RuntimeError):
    """Raised when VLM use is requested but no vision model is wired up."""


def assert_vlm_ready(
    rag: Optional[Any] = None,
    vision_model_func: Optional[Callable[..., Any]] = None,
    *,
    ollama_vision_model: str = "llava",
    ollama_base_url: str = "http://localhost:11434",
) -> None:
    """Fail loud if VLM is not ready.

    Checks, in order:
      1. A vision_model_func was passed in, OR
      2. rag has a non-None vision_model_func attribute, OR
      3. Ollama is reachable and the named vision model is present locally.

    Any of the three passes the check. None of them raises VLMNotConfiguredError.
    """
    # Path 1: explicit function argument
    if vision_model_func is not None and callable(vision_model_func):
        return

    # Path 2: rag instance has a vision function attached
    if rag is not None:
        vf = getattr(rag, "vision_model_func", None)
        if callable(vf):
            return

    # Path 3: Ollama has the vision model installed
    if _ollama_has_model(ollama_vision_model, ollama_base_url):
        return

    raise VLMNotConfiguredError(
        "enable_vlm=True was requested, but no vision model is configured.\n"
        "Fix one of the following before retrying:\n"
        f"  - Pull the vision model:  ollama pull {ollama_vision_model}\n"
        "  - Pass vision_model_func=<callable> to assert_vlm_ready(...)\n"
        "  - Attach vision_model_func to the RAGAnything instance before query\n"
        "Refusing to degrade silently to text-only. See "
        "skills/rag-anything/SKILL.md 'VLM loud-fail' for rationale."
    )


def _ollama_has_model(model_name: str, base_url: str) -> bool:
    """Return True if Ollama reports the named model locally."""
    try:
        import urllib.request
        import json

        req = urllib.request.Request(
            url=f"{base_url.rstrip('/')}/api/tags",
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=2) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        models = payload.get("models") or []
        names = {m.get("name", "").split(":")[0] for m in models}
        return model_name.split(":")[0] in names
    except Exception:
        return False


if __name__ == "__main__":
    # CLI smoke test: `python3 vlm-preflight.py [model_name]`
    import sys

    target = sys.argv[1] if len(sys.argv) > 1 else "llava"
    try:
        assert_vlm_ready(ollama_vision_model=target)
        print(f"OK: VLM ready ({target} present on Ollama, or explicit func provided)")
        sys.exit(0)
    except VLMNotConfiguredError as exc:
        print(f"FAIL: {exc}")
        sys.exit(1)
