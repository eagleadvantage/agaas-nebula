#!/usr/bin/env python3
"""
Quick validation script for skills - minimal version
"""

import re
import sys
from pathlib import Path
from typing import Optional

try:
    import yaml
except ModuleNotFoundError:
    yaml = None

MAX_SKILL_NAME_LENGTH = 64
META_TOOL_KEYWORDS = (
    "generates",
    "creates",
    "auto-generates",
    "registers",
    "scaffold",
    "doctrine",
    "orchestrates",
)


def _extract_frontmatter(content: str) -> Optional[str]:
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return "\n".join(lines[1:i])
    return None


def _parse_simple_frontmatter(frontmatter_text: str) -> Optional[dict[str, str]]:
    """
    Minimal fallback parser used when PyYAML is unavailable.
    Supports simple `key: value` mappings used by SKILL.md frontmatter.
    """
    parsed: dict[str, str] = {}
    current_key: Optional[str] = None
    for raw_line in frontmatter_text.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        is_indented = raw_line[:1].isspace()
        if is_indented:
            if current_key is None:
                return None
            current_value = parsed[current_key]
            parsed[current_key] = (
                f"{current_value}\n{stripped}" if current_value else stripped
            )
            continue

        if ":" not in stripped:
            return None
        key, value = stripped.split(":", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            return None
        if (value.startswith('"') and value.endswith('"')) or (
            value.startswith("'") and value.endswith("'")
        ):
            value = value[1:-1]
        parsed[key] = value
        current_key = key
    return parsed


def detect_meta_tool(skill_path: Path, content: Optional[str] = None) -> bool:
    """Return True when SKILL.md content indicates meta-tool behavior."""
    skill_md = skill_path / "SKILL.md"
    if content is None:
        try:
            content = skill_md.read_text(encoding="utf-8")
        except OSError:
            return False
    haystack = content.lower()
    return any(keyword in haystack for keyword in META_TOOL_KEYWORDS)


def validate_meta_tool_review(skill_path):
    """
    Meta-tool review gate.

    Exit code contract:
    - 0 = meta-tool with META_TOOL_REVIEW.md present
    - 1 = meta-tool without review (block)
    - 2 = not a meta-tool
    """
    skill_path = Path(skill_path)
    skill_md = skill_path / "SKILL.md"
    if not skill_md.exists():
        return 1, "SKILL.md not found"

    try:
        content = skill_md.read_text(encoding="utf-8")
    except OSError as e:
        return 1, f"Could not read SKILL.md: {e}"

    if not detect_meta_tool(skill_path, content):
        return 2, "Meta-tool gate: not a meta-tool"

    review_path = skill_path / "META_TOOL_REVIEW.md"
    if review_path.exists():
        return 0, "Meta-tool gate: review present"

    return (
        1,
        "Meta-tool gate: BLOCKED, meta-tool detected but META_TOOL_REVIEW.md is missing. "
        "See skills/meta-tool-governance/META_TOOL_REVIEW_DOCTRINE.md. "
        "Meta-tools require the mandatory Phase 3 independent review gate before packaging.",
    )


def validate_n8n_mcp_first(skill_path):
    """
    Validate that n8n skills use MCP-first approach.
    Returns (is_valid, message) where is_valid is True if passes or is not an n8n skill.
    """
    import json
    import subprocess

    skill_path = Path(skill_path)
    script_path = skill_path / "scripts" / "validate_n8n_mcp_first.py"

    if not script_path.exists():
        return True, "n8n MCP validator not found (skipped)"

    try:
        result = subprocess.run(
            ["python3", str(script_path), str(skill_path)],
            capture_output=True,
            text=True,
            timeout=30,
        )

        output = json.loads(result.stdout)

        if output["status"] == "pass":
            return True, "n8n MCP-First: PASS (or not an n8n skill)"
        if output["status"] == "warn":
            violations = "\n  ".join(
                [
                    f"Line {v['line']}: {v['rewrite_instruction']}"
                    for v in output.get("violations", [])
                ]
            )
            return True, f"n8n MCP-First: WARN\n  {violations}"

        violations = "\n  ".join(
            [
                f"Line {v['line']}: {v['rewrite_instruction']}"
                for v in output.get("violations", [])
            ]
        )
        return False, f"n8n MCP-First: BLOCKED\n  {violations}"
    except Exception as e:
        return False, f"n8n MCP validator error: {e}"


def validate_skill(skill_path):
    """Basic validation of a skill."""
    skill_path = Path(skill_path)

    skill_md = skill_path / "SKILL.md"
    if not skill_md.exists():
        return False, "SKILL.md not found"

    try:
        content = skill_md.read_text(encoding="utf-8")
    except OSError as e:
        return False, f"Could not read SKILL.md: {e}"

    meta_code, meta_message = validate_meta_tool_review(skill_path)
    if meta_code == 1:
        return False, meta_message

    frontmatter_text = _extract_frontmatter(content)
    if frontmatter_text is None:
        return False, "Invalid frontmatter format"
    if yaml is not None:
        try:
            frontmatter = yaml.safe_load(frontmatter_text)
            if not isinstance(frontmatter, dict):
                return False, "Frontmatter must be a YAML dictionary"
        except yaml.YAMLError as e:
            return False, f"Invalid YAML in frontmatter: {e}"
    else:
        frontmatter = _parse_simple_frontmatter(frontmatter_text)
        if frontmatter is None:
            return (
                False,
                "Invalid YAML in frontmatter: unsupported syntax without PyYAML installed",
            )

    allowed_properties = {"name", "description", "license", "allowed-tools", "metadata"}

    unexpected_keys = set(frontmatter.keys()) - allowed_properties
    if unexpected_keys:
        allowed = ", ".join(sorted(allowed_properties))
        unexpected = ", ".join(sorted(unexpected_keys))
        return (
            False,
            f"Unexpected key(s) in SKILL.md frontmatter: {unexpected}. Allowed properties are: {allowed}",
        )

    if "name" not in frontmatter:
        return False, "Missing 'name' in frontmatter"
    if "description" not in frontmatter:
        return False, "Missing 'description' in frontmatter"

    name = frontmatter.get("name", "")
    if not isinstance(name, str):
        return False, f"Name must be a string, got {type(name).__name__}"
    name = name.strip()
    if name:
        if not re.match(r"^[a-z0-9-]+$", name):
            return (
                False,
                f"Name '{name}' should be hyphen-case (lowercase letters, digits, and hyphens only)",
            )
        if name.startswith("-") or name.endswith("-") or "--" in name:
            return (
                False,
                f"Name '{name}' cannot start/end with hyphen or contain consecutive hyphens",
            )
        if len(name) > MAX_SKILL_NAME_LENGTH:
            return (
                False,
                f"Name is too long ({len(name)} characters). "
                f"Maximum is {MAX_SKILL_NAME_LENGTH} characters.",
            )

    description = frontmatter.get("description", "")
    if not isinstance(description, str):
        return False, f"Description must be a string, got {type(description).__name__}"
    description = description.strip()
    if description:
        if "<" in description or ">" in description:
            return False, "Description cannot contain angle brackets (< or >)"
        if len(description) > 1024:
            return (
                False,
                f"Description is too long ({len(description)} characters). Maximum is 1024 characters.",
            )

    n8n_valid, n8n_msg = validate_n8n_mcp_first(skill_path)
    if not n8n_valid:
        return False, n8n_msg

    suffix = meta_message if meta_code == 0 else "Meta-tool gate: not applicable"
    return True, f"Skill is valid! ({suffix}; n8n check: {n8n_msg})"


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--meta-tool-check":
        code, message = validate_meta_tool_review(sys.argv[2])
        print(message)
        sys.exit(code)

    if len(sys.argv) != 2:
        print("Usage: python quick_validate.py <skill_directory>")
        print("   or: python quick_validate.py --meta-tool-check <skill_directory>")
        sys.exit(1)

    valid, message = validate_skill(sys.argv[1])
    print(message)
    sys.exit(0 if valid else 1)
