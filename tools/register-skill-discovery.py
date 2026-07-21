#!/usr/bin/env python3
"""Register one SKILL.md in existing workspace discovery indexes without reshaping them.

This utility preserves the current JSON schemas used by:
- .agents/skill-trigger-index.json
- agents/skill-trigger-index.json
- config/trigger-index.json

It is intentionally conservative because some existing indexes contain curated
trigger phrases that must not be replaced by a full frontmatter-only rebuild.
"""

from __future__ import annotations

import argparse
import json
import os
import re
from datetime import date, datetime, timezone
from pathlib import Path


def parse_frontmatter(skill_md: Path) -> dict:
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    if not text.startswith("---"):
        raise SystemExit(f"missing frontmatter: {skill_md}")
    _, raw, _ = text.split("---", 2)
    data: dict[str, object] = {}
    current_key = None
    for line in raw.splitlines():
        if not line.strip():
            continue
        if re.match(r"^[A-Za-z0-9_-]+:\s*", line):
            key, value = line.split(":", 1)
            key = key.strip()
            value = value.strip()
            current_key = key
            if key == "trigger-phrases" and value == "":
                data[key] = []
            elif value in ("|-", ">-"):
                data[key] = ""
            else:
                data[key] = value
        elif line.startswith("  - ") and current_key:
            data.setdefault(current_key, [])
            if isinstance(data[current_key], list):
                data[current_key].append(line[4:].strip())
        elif current_key and isinstance(data.get(current_key), str):
            continuation = line.strip()
            if continuation:
                data[current_key] = (str(data[current_key]) + " " + continuation).strip()
    return data


def unique(items: list[str]) -> list[str]:
    seen = set()
    out = []
    for item in items:
        item = str(item).strip()
        if item and item not in seen:
            out.append(item)
            seen.add(item)
    return out


def update_agents_index(path: Path, name: str, triggers: list[str]) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    data.setdefault("skills", {})[name] = triggers
    data["skill_count"] = len(data.get("skills", {}))
    data["trigger_count"] = sum(len(v) for v in data.get("skills", {}).values() if isinstance(v, list))
    if "total_skills" in data:
        data["total_skills"] = data["skill_count"]
    if "total_triggers" in data:
        data["total_triggers"] = data["trigger_count"]
    data["update_date"] = date.today().isoformat()
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def update_config_index(path: Path, name: str, description: str, triggers: list[str]) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    data.setdefault("trigger_phrases", {})[name] = {
        "skill_name": name,
        "description": description,
        "triggers": triggers,
    }
    data["last_updated"] = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("skill_dir", help="Skill directory name under skills/")
    args = parser.parse_args()

    root = Path(os.environ.get("ASA_WORKSPACE_DIR", Path.cwd()))
    skill_md = root / "skills" / args.skill_dir / "SKILL.md"
    fm = parse_frontmatter(skill_md)
    name = str(fm.get("name") or args.skill_dir).strip()
    description = str(fm.get("description") or "").strip()
    triggers = unique(fm.get("trigger-phrases", []) if isinstance(fm.get("trigger-phrases"), list) else [])
    if not name or not triggers:
        raise SystemExit("skill name and trigger-phrases are required")

    update_agents_index(root / ".agents" / "skill-trigger-index.json", name, triggers)
    update_agents_index(root / "agents" / "skill-trigger-index.json", name, triggers)
    update_config_index(root / "config" / "trigger-index.json", name, description, triggers)
    print(f"registered {name}: {len(triggers)} triggers")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
