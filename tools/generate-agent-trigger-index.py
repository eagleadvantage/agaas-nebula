#!/usr/bin/env python3
"""Generate .agents/skill-trigger-index.json from skills/*/SKILL.md frontmatter.

This repository-local generator complements tools/trigger-indexer.py, whose output
shape is config/trigger-index.json. It preserves the compact mapping shape used
by .agents/skill-trigger-index.json for agent discovery.
"""

from __future__ import annotations

import json
import os
from datetime import date
from pathlib import Path

try:
    import yaml
except ImportError as exc:  # pragma: no cover
    raise SystemExit("PyYAML is required to generate the trigger index") from exc


def extract_frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    data = yaml.safe_load(parts[1]) or {}
    return data if isinstance(data, dict) else {}


def main() -> int:
    root = Path(os.environ.get("ASA_WORKSPACE_DIR", Path.cwd()))
    skills_dir = root / "skills"
    out_path = root / ".agents" / "skill-trigger-index.json"
    if not skills_dir.exists():
        raise SystemExit(f"skills directory not found: {skills_dir}")

    skills: dict[str, list[str]] = {}
    trigger_count = 0
    for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
        fm = extract_frontmatter(skill_md)
        name = str(fm.get("name") or skill_md.parent.name).strip()
        triggers = fm.get("trigger-phrases") or []
        if not isinstance(triggers, list):
            triggers = []
        cleaned = []
        seen = set()
        for phrase in triggers:
            phrase = str(phrase).strip()
            if phrase and phrase not in seen:
                cleaned.append(phrase)
                seen.add(phrase)
        if name:
            skills[name] = cleaned
            trigger_count += len(cleaned)

    payload = {
        "version": 1,
        "generated_by": "tools/generate-agent-trigger-index.py",
        "skill_count": len(skills),
        "trigger_count": trigger_count,
        "update_date": date.today().isoformat(),
        "note": "Generated from skills/*/SKILL.md frontmatter. Do not hand-edit unless repairing a generator failure.",
        "skills": skills,
        "total_skills": len(skills),
        "total_triggers": trigger_count,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {out_path}: {len(skills)} skills, {trigger_count} triggers")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
