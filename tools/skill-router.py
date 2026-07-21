#!/usr/bin/env python3
"""
Skill Router -- Discover and route work to the right skill.

Usage:
  python3 tools/skill-router.py "user request here"
  python3 tools/skill-router.py "I need to write a Python file safely"

Outputs JSON with top 3 skill recommendations ranked by confidence.
"""

import json
import sys
import os
from pathlib import Path
from difflib import SequenceMatcher
from typing import Dict, List, Tuple, Optional


class SkillRouter:
    """Route user requests to skills based on trigger phrase matching."""

    def __init__(self, trigger_index_path: str = "config/trigger-index.json"):
        """
        Initialize router with trigger index.

        Args:
            trigger_index_path: Path to trigger-index.json
        """
        self.trigger_index = self._load_trigger_index(trigger_index_path)
        self.skills = self.trigger_index.get("trigger_phrases", {})
        self.workspace_root = self._find_workspace_root()

    def _find_workspace_root(self) -> Path:
        """Find workspace root by looking for AGENTS.md."""
        current = Path.cwd()
        for _ in range(5):  # Check up to 5 levels up
            if (current / "AGENTS.md").exists():
                return current
            current = current.parent
        # Fallback to env variable or current directory
        return Path(os.environ.get("OPENCLAW_WORKSPACE", "."))

    def _load_trigger_index(self, path: str) -> Dict:
        """Load trigger index from JSON file."""
        try:
            # Try relative to workspace root
            workspace = self._find_workspace_root()
            full_path = workspace / path
            if full_path.exists():
                with open(full_path) as f:
                    return json.load(f)
            # Try as-is
            with open(path) as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Error: Could not find trigger index at {path}")
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in trigger index: {e}")
            sys.exit(1)

    def _similarity_ratio(self, a: str, b: str) -> float:
        """Calculate fuzzy match ratio between two strings."""
        return SequenceMatcher(None, a.lower(), b.lower()).ratio()

    def _tokenize(self, text: str) -> List[str]:
        """Split text into tokens for matching."""
        # Simple tokenization: split on whitespace and punctuation
        import re

        tokens = re.split(r"[\s\-_.,!?:;]+", text.lower())
        return [t for t in tokens if t]  # Remove empty strings

    def score_skill(self, request: str, skill_name: str) -> float:
        """
        Score how well a skill matches the request.

        Uses:
        1. Exact phrase matching (highest weight)
        2. Fuzzy token matching
        3. Description matching

        Args:
            request: User's natural language request
            skill_name: Name of the skill

        Returns:
            Confidence score 0.0-1.0
        """
        if skill_name not in self.skills:
            return 0.0

        skill = self.skills[skill_name]
        triggers = skill.get("triggers", [])
        description = skill.get("description", "")

        request_lower = request.lower()
        request_tokens = self._tokenize(request)

        scores = []

        # 1. Exact phrase matches (weight: 1.0)
        for trigger in triggers:
            if trigger in request_lower:
                scores.append(1.0)
            elif self._similarity_ratio(request, trigger) > 0.75:
                scores.append(0.85)

        # 2. Token-level matches (weight: 0.6)
        trigger_tokens = set()
        for trigger in triggers:
            trigger_tokens.update(self._tokenize(trigger))

        matched_tokens = 0
        for token in request_tokens:
            for ttok in trigger_tokens:
                if self._similarity_ratio(token, ttok) > 0.7:
                    matched_tokens += 1
                    break

        if request_tokens:
            token_match_ratio = matched_tokens / len(request_tokens)
            scores.append(0.6 * token_match_ratio)

        # 3. Description match (weight: 0.3)
        description_sim = self._similarity_ratio(request, description)
        if description_sim > 0.4:
            scores.append(0.3 * description_sim)

        # Return max score, or 0 if no scores
        return max(scores) if scores else 0.0

    def route(self, request: str, top_n: int = 3) -> List[Dict]:
        """
        Route a user request to the top N matching skills.

        Args:
            request: User's natural language request
            top_n: Number of top recommendations to return

        Returns:
            List of dicts with skill recommendations, ranked by confidence
        """
        if not request or not request.strip():
            return []

        # Score all skills
        scored = []
        for skill_name in self.skills:
            score = self.score_skill(request, skill_name)
            if score > 0:  # Only include skills with non-zero score
                scored.append((skill_name, score))

        # Sort by score descending
        scored.sort(key=lambda x: x[1], reverse=True)

        # Build result
        result = []
        for rank, (skill_name, confidence) in enumerate(scored[:top_n], 1):
            skill_info = self.skills[skill_name]

            # Find which triggers matched
            matched_triggers = []
            for trigger in skill_info.get("triggers", []):
                if self._similarity_ratio(request, trigger) > 0.6:
                    matched_triggers.append(trigger)

            # Load full SKILL.md for top match
            skill_doc = None
            if rank == 1:
                skill_doc = self._load_skill_md(skill_name)

            result.append(
                {
                    "rank": rank,
                    "skill": skill_name,
                    "confidence": round(confidence, 2),
                    "description": skill_info.get("description", ""),
                    "matched_triggers": matched_triggers[:3],  # Top 3
                    "reason": f"Matches {len(matched_triggers)} trigger phrase(s), "
                    f"confidence {round(confidence * 100, 0):.0f}%",
                    "skill_doc_excerpt": skill_doc,
                }
            )

        return result

    def _load_skill_md(self, skill_name: str) -> Optional[str]:
        """Load first 300 characters of skill SKILL.md."""
        try:
            workspace = self._find_workspace_root()
            skill_path = workspace / "skills" / skill_name / "SKILL.md"

            if skill_path.exists():
                with open(skill_path) as f:
                    content = f.read()
                # Return first 500 chars
                return content[:500]
            return None
        except Exception:
            return None

    def to_json(self, result: List[Dict]) -> str:
        """Serialize result to JSON."""
        return json.dumps(result, indent=2)


def main():
    """CLI entry point."""
    if len(sys.argv) < 2:
        print("Usage: python3 tools/skill-router.py 'user request here'")
        print("\nExample:")
        print("  python3 tools/skill-router.py 'I need to write files safely'")
        sys.exit(1)

    # Join all args into request (handle quotes)
    request = " ".join(sys.argv[1:])

    router = SkillRouter()
    result = router.route(request, top_n=3)

    # Output JSON
    print(router.to_json(result))


if __name__ == "__main__":
    main()
