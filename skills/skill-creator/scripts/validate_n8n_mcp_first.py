#!/usr/bin/env python3
"""
n8n MCP-First Validator (v4 - Conservative, webhook-aware)
Enforces: Use n8n MCP server for workflow creation/modification.
Do NOT use raw REST workflow JSON mutation.

Cites: skills/n8n/SKILL.md -> Canonical Rules -> Rule 1
"""

import sys
import json
from pathlib import Path


class ValidatorResult:
    def __init__(self):
        self.status = "pass"
        self.violations = []

    def add_violation(self, class_type, file_path, line_no, match_text, rewrite):
        self.status = "block" if class_type in ["A", "B"] else self.status
        self.violations.append({
            "class": class_type,
            "file": str(file_path),
            "line": line_no,
            "match": match_text[:100],
            "rule_cited": "skills/n8n/SKILL.md Canonical Rule 1",
            "rewrite_instruction": rewrite
        })

    def to_json(self):
        return {"status": self.status, "violations": self.violations}


class N8nMcpValidator:
    def __init__(self, skill_path):
        self.skill_path = Path(skill_path)
        self.result = ValidatorResult()
        self.is_n8n_skill = self._detect_n8n_skill()

    def _detect_n8n_skill(self):
        skill_md = self.skill_path / "SKILL.md"
        if not skill_md.exists():
            return False
        content = skill_md.read_text()
        return any(m in content for m in ["n8n", "n8n__", "localhost:5678"])

    def validate(self):
        if not self.is_n8n_skill:
            return self.result
        self._scan_directory(self.skill_path)
        return self.result

    def _scan_directory(self, directory):
        for file_path in directory.rglob("*"):
            if file_path.is_file() and file_path.suffix in [".md", ".py", ".sh", ".ts", ".js"]:
                self._scan_file(file_path)

    def _scan_file(self, file_path):
        try:
            content = file_path.read_text()
        except:
            return

        lines = content.split("\n")
        for line_no, line in enumerate(lines, 1):
            self._check_class_a(file_path, line_no, line)
            self._check_class_b(file_path, line_no, line)

    def _check_class_a(self, file_path, line_no, line):
        """Class A: REST API calls mutating workflows (NOT webhook triggers)"""
        if "curl" not in line.lower():
            return

        # Exclude webhook triggers (those are allowed)
        if "/webhook/" in line.lower():
            return

        # Exclude health checks
        if any(x in line.lower() for x in ["/health", "healthz"]):
            return

        # Only flag if it's a workflow mutation endpoint
        if "http" in line.lower() and "POST" in line.upper():
            # Check if it targets workflows API (not other endpoints)
            if "/api/" in line.lower() or "/rest/" in line.lower():
                self.result.add_violation(
                    "A", file_path, line_no, line.strip(),
                    "Use n8n MCP tools instead of REST API for workflow mutations."
                )

    def _check_class_b(self, file_path, line_no, line):
        """Class B: Manual export-edit-reimport instruction sequences"""
        # Only flag if BOTH export and import/edit keywords appear clearly
        lower = line.lower()
        has_export = "export" in lower and "workflow" in lower
        has_import_or_edit = any(w in lower for w in ["import", "re-import", "reimport", "edit"])

        if has_export and has_import_or_edit and not any(x in lower for x in ["mcp", "tool", "api key", "do not"]):
            self.result.add_violation(
                "B", file_path, line_no, line.strip(),
                "Manual export-edit-import bypasses MCP. Use n8n__get_workflow_details + n8n__update_workflow."
            )


def main():
    if len(sys.argv) < 2:
        print(json.dumps({"status": "error", "message": "Usage: validate_n8n_mcp_first.py <skill_path>"}))
        sys.exit(1)

    skill_path = sys.argv[1]
    validator = N8nMcpValidator(skill_path)
    result = validator.validate()

    print(json.dumps(result.to_json(), indent=2))

    if result.status == "block":
        sys.exit(1)
    elif result.status == "warn":
        sys.exit(2)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()
