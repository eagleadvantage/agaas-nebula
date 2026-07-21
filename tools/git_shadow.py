#!/usr/bin/env python3
"""
git_shadow.py - Shadow Git Repository for Workspace State Persistence

Maintains a parallel git repo in .shadow/ that auto-commits workspace state
after major task steps. Enables fast, granular rollback without affecting
live workspace history or n8n workflows.

Usage:
    shadow = GitShadow(workspace_path)
    shadow.init()
    shadow.commit(task_id="EPIC-001", step=1, message="Applied PR", metadata={...})
    state = shadow.restore(commit_hash)
    history = shadow.log(limit=10)
"""

import json
import os
import subprocess
import hashlib
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List, Any, Tuple


class GitShadowError(Exception):
    """Base error for git shadow operations."""
    pass


class GitShadow:
    """Manages parallel shadow git repository for workspace state."""

    def __init__(self, workspace_path: str, shadow_dir: str = ".shadow"):
        self.workspace_path = Path(workspace_path).resolve()
        self.shadow_path = self.workspace_path / shadow_dir
        self.git_dir = self.shadow_path / ".git"
        self.metadata_file = self.shadow_path / "SHADOW_META.json"
        self._ensure_workspace()

    def _ensure_workspace(self):
        """Verify workspace exists and is accessible."""
        if not self.workspace_path.exists():
            raise GitShadowError(f"Workspace not found: {self.workspace_path}")

    def init(self) -> bool:
        """Initialize shadow git repository. Idempotent."""
        if self.git_dir.exists():
            return False  # Already initialized

        self.shadow_path.mkdir(parents=True, exist_ok=True)

        try:
            subprocess.run(
                ["git", "init"],
                cwd=str(self.shadow_path),
                check=True,
                capture_output=True,
                text=True,
            )
            self._setup_gitignore()
            self._init_metadata()
            return True
        except subprocess.CalledProcessError as e:
            raise GitShadowError(f"Failed to init shadow repo: {e.stderr}")

    def _setup_gitignore(self):
        """Create .gitignore for shadow repo."""
        gitignore = self.shadow_path / ".gitignore"
        gitignore.write_text("*.pyc\n__pycache__/\n.DS_Store\n*.swp\n")

    def _init_metadata(self):
        """Initialize metadata file tracking all commits."""
        meta = {
            "created_at": datetime.utcnow().isoformat(),
            "version": "1.0",
            "commits": [],
            "recovery_points": []
        }
        self._write_metadata(meta)

    def _read_metadata(self) -> Dict[str, Any]:
        """Read shadow metadata."""
        if not self.metadata_file.exists():
            return {"commits": [], "recovery_points": []}
        try:
            return json.loads(self.metadata_file.read_text())
        except (json.JSONDecodeError, OSError):
            return {"commits": [], "recovery_points": []}

    def _write_metadata(self, meta: Dict[str, Any]):
        """Write shadow metadata atomically."""
        temp_file = self.metadata_file.with_suffix(".tmp")
        temp_file.write_text(json.dumps(meta, indent=2))
        temp_file.replace(self.metadata_file)

    def commit(
        self,
        task_id: str,
        step: int,
        message: str,
        metadata: Optional[Dict[str, Any]] = None,
        include_files: Optional[List[str]] = None,
    ) -> str:
        """
        Commit workspace state to shadow repo.

        Args:
            task_id: EPIC identifier (e.g., "EPIC-001")
            step: Step number in task sequence
            message: Human-readable commit message
            metadata: Additional metadata (stored in commit message as JSON)
            include_files: List of files to include (default: all tracked)

        Returns:
            Commit hash (short form)
        """
        if not self.git_dir.exists():
            self.init()

        # Prepare commit metadata
        meta = metadata or {}
        meta.update({
            "task_id": task_id,
            "step": step,
            "timestamp": datetime.utcnow().isoformat(),
            "workspace_hash": self._hash_workspace_state(),
        })

        # Add or update all files in shadow repo
        try:
            self._copy_workspace_state(include_files)
            subprocess.run(
                ["git", "add", "-A"],
                cwd=str(self.shadow_path),
                check=True,
                capture_output=True,
            )

            # Compose commit message with metadata
            commit_msg = f"{message}\n\n[META]\n{json.dumps(meta)}"

            result = subprocess.run(
                ["git", "commit", "-m", commit_msg],
                cwd=str(self.shadow_path),
                capture_output=True,
                text=True,
            )

            if result.returncode != 0:
                if "nothing to commit" in result.stderr:
                    return self._last_commit_hash()
                raise GitShadowError(f"Commit failed: {result.stderr}")

            commit_hash = self._last_commit_hash()

            # Update metadata tracking
            meta_data = self._read_metadata()
            meta_data["commits"].append({
                "hash": commit_hash,
                "task_id": task_id,
                "step": step,
                "timestamp": meta["timestamp"],
                "message": message,
            })
            self._write_metadata(meta_data)

            return commit_hash

        except subprocess.CalledProcessError as e:
            raise GitShadowError(f"Failed to commit: {e.stderr}")

    def _copy_workspace_state(self, include_files: Optional[List[str]] = None):
        """Copy workspace files to shadow repo."""
        exclude_dirs = {".git", ".shadow", "__pycache__", ".pytest_cache", "node_modules"}

        for root, dirs, files in os.walk(self.workspace_path):
            # Filter excluded directories
            dirs[:] = [d for d in dirs if d not in exclude_dirs]

            rel_root = Path(root).relative_to(self.workspace_path)

            for file in files:
                src = Path(root) / file
                rel_path = rel_root / file

                # Skip if filtering by include_files
                if include_files and str(rel_path) not in include_files:
                    continue

                dst = self.shadow_path / rel_path
                dst.parent.mkdir(parents=True, exist_ok=True)

                try:
                    shutil.copy2(src, dst)
                except (OSError, IOError):
                    pass  # Skip inaccessible files

    def _hash_workspace_state(self) -> str:
        """Generate hash of current workspace state."""
        h = hashlib.sha256()
        for root, dirs, files in os.walk(self.workspace_path):
            dirs[:] = [d for d in dirs if d not in {".git", ".shadow"}]
            for file in sorted(files):
                path = Path(root) / file
                try:
                    h.update(path.read_bytes())
                except (OSError, IOError):
                    pass
        return h.hexdigest()[:12]

    def _last_commit_hash(self) -> str:
        """Get short hash of last commit."""
        try:
            result = subprocess.run(
                ["git", "rev-parse", "--short", "HEAD"],
                cwd=str(self.shadow_path),
                capture_output=True,
                text=True,
                check=True,
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError:
            return ""

    def restore(self, commit_hash: str) -> Tuple[bool, str]:
        """
        Restore workspace state from commit.

        Args:
            commit_hash: Git commit hash (short or full)

        Returns:
            (success, message)
        """
        if not self.git_dir.exists():
            return False, "Shadow repo not initialized"

        try:
            # Verify commit exists
            subprocess.run(
                ["git", "rev-parse", commit_hash],
                cwd=str(self.shadow_path),
                check=True,
                capture_output=True,
            )

            # Get files from commit
            result = subprocess.run(
                ["git", "ls-tree", "-r", "--name-only", commit_hash],
                cwd=str(self.shadow_path),
                capture_output=True,
                text=True,
                check=True,
            )

            files = result.stdout.strip().split("\n")

            # Restore files to workspace
            for file in files:
                if not file:
                    continue

                src = self.shadow_path / file
                dst = self.workspace_path / file

                if src.exists():
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, dst)

            return True, f"Restored from {commit_hash}"

        except subprocess.CalledProcessError as e:
            return False, f"Restore failed: {e.stderr}"

    def log(self, limit: int = 10, task_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get commit history.

        Args:
            limit: Number of commits to return
            task_id: Filter by task ID

        Returns:
            List of commit records
        """
        meta = self._read_metadata()
        commits = meta.get("commits", [])

        if task_id:
            commits = [c for c in commits if c.get("task_id") == task_id]

        return commits[-limit:]

    def mark_recovery_point(self, name: str, commit_hash: str, description: str = ""):
        """Mark a commit as a recovery point."""
        meta = self._read_metadata()
        meta["recovery_points"].append({
            "name": name,
            "hash": commit_hash,
            "description": description,
            "created_at": datetime.utcnow().isoformat(),
        })
        self._write_metadata(meta)

    def cleanup(self, keep_commits: int = 100):
        """Clean up old commits, keeping recent N."""
        meta = self._read_metadata()
        if len(meta["commits"]) > keep_commits:
            meta["commits"] = meta["commits"][-keep_commits:]
            self._write_metadata(meta)

    def status(self) -> Dict[str, Any]:
        """Get shadow repo status."""
        if not self.git_dir.exists():
            return {"initialized": False}

        commits = self._read_metadata().get("commits", [])
        return {
            "initialized": True,
            "workspace": str(self.workspace_path),
            "shadow_path": str(self.shadow_path),
            "commit_count": len(commits),
            "last_commit": commits[-1] if commits else None,
        }


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: git_shadow.py init|status|log")
        sys.exit(1)

    shadow = GitShadow("~/.openclaw/workspace")

    if sys.argv[1] == "init":
        shadow.init()
        print("Shadow repo initialized")
    elif sys.argv[1] == "status":
        print(json.dumps(shadow.status(), indent=2))
    elif sys.argv[1] == "log":
        print(json.dumps(shadow.log(), indent=2))
