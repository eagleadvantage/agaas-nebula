#!/usr/bin/env python3
"""
SkillKit Installer

CLI tool for installing skills and resolving dependencies.
Usage: python3 tools/skillkit-installer.py install json-safe-file-writing
"""

import os
import json
import sys
import shutil
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Set, Optional
import hashlib

class SkillKitInstaller:
    """Install skills from SkillKit registry."""
    
    def __init__(self, workspace_root: str, install_root: Optional[str] = None):
        self.workspace_root = Path(workspace_root)
        self.install_root = Path(install_root) if install_root else Path.home() / ".skillkit"
        self.registry_file = self.workspace_root / "config" / "skillkit-registry.json"
        self.dep_map_file = self.workspace_root / "config" / "skillkit-dependency-map.json"
        self.log_dir = self.install_root / "logs"
        self.skills_dir = self.install_root / "skills"
        
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.skills_dir.mkdir(parents=True, exist_ok=True)
        
        self.registry = self._load_registry()
        self.dep_map = self._load_dep_map()
        self.install_log = []
        
    def _load_registry(self) -> Dict:
        """Load SkillKit registry."""
        if not self.registry_file.exists():
            print(f"Error: Registry not found: {self.registry_file}")
            print("Run: python3 tools/skillkit-manifest-generator.py")
            sys.exit(1)
            
        with open(self.registry_file) as f:
            return json.load(f)
            
    def _load_dep_map(self) -> Dict:
        """Load dependency map."""
        if not self.dep_map_file.exists():
            return {"skills": {}}
            
        with open(self.dep_map_file) as f:
            return json.load(f)
            
    def find_skill(self, skill_name: str) -> Optional[Dict]:
        """Find skill in registry."""
        for skill in self.registry.get("skills", []):
            if skill["name"] == skill_name:
                return skill
        return None
        
    def resolve_dependencies(self, skill_name: str) -> List[str]:
        """Resolve all dependencies (direct + transitive)."""
        skill = self.find_skill(skill_name)
        if not skill:
            return []
            
        deps = skill.get("dependencies", [])
        all_deps = set(deps)
        
        # Get transitive deps from dependency map
        transitive = (
            self.dep_map
            .get("skills", {})
            .get(skill_name, {})
            .get("transitive_dependencies", [])
        )
        all_deps.update(transitive)
        
        return sorted(all_deps)
        
    def install_skill(self, skill_name: str, force: bool = False) -> bool:
        """Install a skill and its dependencies."""
        skill = self.find_skill(skill_name)
        if not skill:
            print(f"Error: Skill '{skill_name}' not found in registry")
            return False
            
        print(f"\nInstalling: {skill_name}")
        print(f"  Version: {skill['version']}")
        print(f"  Author: {skill['author']}")
        
        # Resolve dependencies
        dependencies = self.resolve_dependencies(skill_name)
        if dependencies:
            print(f"  Dependencies: {', '.join(dependencies)}")
            
        # Install dependencies first
        for dep in dependencies:
            if not self._is_installed(dep):
                print(f"  Installing dependency: {dep}")
                if not self.install_skill(dep, force):
                    print(f"  Error: Failed to install dependency: {dep}")
                    return False
                    
        # Install the skill
        if not self._copy_skill(skill_name, skill["skill_path"], force):
            return False
            
        # Log installation
        self._log_installation(skill_name, skill["version"], dependencies)
        
        print(f"✓ {skill_name} installed successfully")
        return True
        
    def _is_installed(self, skill_name: str) -> bool:
        """Check if skill is already installed."""
        return (self.skills_dir / skill_name).exists()
        
    def _copy_skill(self, skill_name: str, skill_path: str, force: bool = False) -> bool:
        """Copy skill from workspace to install location."""
        src = self.workspace_root / skill_path
        dst = self.skills_dir / skill_name
        
        if dst.exists():
            if force:
                print(f"  Removing existing installation: {dst}")
                shutil.rmtree(dst)
            else:
                print(f"  Already installed: {skill_name}")
                return True
                
        if not src.exists():
            print(f"  Error: Source not found: {src}")
            return False
            
        try:
            shutil.copytree(src, dst)
            print(f"  Copied to: {dst}")
            return True
        except Exception as e:
            print(f"  Error copying skill: {e}")
            return False
            
    def _log_installation(self, skill_name: str, version: str, deps: List[str]) -> None:
        """Log installation event."""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "skill": skill_name,
            "version": version,
            "dependencies": deps,
            "status": "installed",
        }
        
        self.install_log.append(log_entry)
        
        # Append to log file
        log_file = self.log_dir / "installations.jsonl"
        with open(log_file, "a") as f:
            f.write(json.dumps(log_entry) + "\n")
            
    def uninstall_skill(self, skill_name: str) -> bool:
        """Uninstall a skill."""
        skill_path = self.skills_dir / skill_name
        
        if not skill_path.exists():
            print(f"Error: Skill '{skill_name}' not installed")
            return False
            
        try:
            shutil.rmtree(skill_path)
            print(f"✓ {skill_name} uninstalled")
            
            # Log uninstallation
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "skill": skill_name,
                "status": "uninstalled",
            }
            log_file = self.log_dir / "installations.jsonl"
            with open(log_file, "a") as f:
                f.write(json.dumps(log_entry) + "\n")
                
            return True
        except Exception as e:
            print(f"Error uninstalling skill: {e}")
            return False
            
    def list_installed(self) -> None:
        """List all installed skills."""
        if not self.skills_dir.exists():
            print("No skills installed")
            return
            
        installed = [d.name for d in self.skills_dir.iterdir() if d.is_dir()]
        
        if not installed:
            print("No skills installed")
            return
            
        print(f"\nInstalled skills ({len(installed)}):")
        for skill in sorted(installed):
            skill_obj = self.find_skill(skill)
            version = skill_obj["version"] if skill_obj else "unknown"
            print(f"  • {skill} (v{version})")
            
    def list_available(self) -> None:
        """List all available skills in registry."""
        skills = self.registry.get("skills", [])
        print(f"\nAvailable skills ({len(skills)}):")
        
        for skill in sorted(skills, key=lambda s: s["name"]):
            installed = " [INSTALLED]" if self._is_installed(skill["name"]) else ""
            print(f"  • {skill['name']:<40} v{skill['version']:<8} {skill['category']}{installed}")
            
    def show_info(self, skill_name: str) -> None:
        """Show detailed skill information."""
        skill = self.find_skill(skill_name)
        if not skill:
            print(f"Error: Skill '{skill_name}' not found")
            return
            
        print(f"\nSkill: {skill['display_name']}")
        print(f"  Name: {skill['name']}")
        print(f"  Version: {skill['version']}")
        print(f"  Author: {skill['author']}")
        print(f"  Category: {skill['category']}")
        print(f"  Description: {skill['description']}")
        print(f"  Compatible Agents: {', '.join(skill['compatible_agents'])}")
        
        if skill['dependencies']:
            print(f"  Dependencies: {', '.join(skill['dependencies'])}")
            
        if skill['trigger_phrases']:
            print(f"  Triggers: {', '.join(skill['trigger_phrases'][:5])}")
            
        installed = self._is_installed(skill_name)
        print(f"  Installed: {'Yes' if installed else 'No'}")
        
    def search(self, query: str) -> None:
        """Search for skills by name or description."""
        query = query.lower()
        skills = self.registry.get("skills", [])
        
        results = [
            s for s in skills
            if query in s["name"].lower()
            or query in s["description"].lower()
            or any(query in phrase for phrase in s.get("trigger_phrases", []))
        ]
        
        if not results:
            print(f"No skills found matching '{query}'")
            return
            
        print(f"\nFound {len(results)} skill(s) matching '{query}':")
        for skill in results:
            print(f"  • {skill['name']} - {skill['description'][:60]}")

def main():
    parser = argparse.ArgumentParser(
        description="SkillKit Installer - Install skills and manage dependencies",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s install json-safe-file-writing
  %(prog)s install github --force
  %(prog)s uninstall json-safe-file-writing
  %(prog)s list-installed
  %(prog)s list-available
  %(prog)s info n8n
  %(prog)s search github
        """
    )
    
    parser.add_argument("command", choices=[
        "install", "uninstall", "list-installed", "list-available", "info", "search"
    ], help="Command to execute")
    
    parser.add_argument("skill", nargs="?", help="Skill name")
    parser.add_argument("--force", action="store_true", help="Force reinstall")
    parser.add_argument("--install-root", help="Installation root directory")
    
    args = parser.parse_args()
    
    workspace_root = os.getenv("OPENCLAW_WORKSPACE") or os.path.expanduser("~/.openclaw/workspace")
    installer = SkillKitInstaller(workspace_root, args.install_root)
    
    try:
        if args.command == "install":
            if not args.skill:
                print("Error: skill name required")
                sys.exit(1)
            success = installer.install_skill(args.skill, args.force)
            sys.exit(0 if success else 1)
            
        elif args.command == "uninstall":
            if not args.skill:
                print("Error: skill name required")
                sys.exit(1)
            success = installer.uninstall_skill(args.skill)
            sys.exit(0 if success else 1)
            
        elif args.command == "list-installed":
            installer.list_installed()
            
        elif args.command == "list-available":
            installer.list_available()
            
        elif args.command == "info":
            if not args.skill:
                print("Error: skill name required")
                sys.exit(1)
            installer.show_info(args.skill)
            
        elif args.command == "search":
            if not args.skill:
                print("Error: search query required")
                sys.exit(1)
            installer.search(args.skill)
            
    except KeyboardInterrupt:
        print("\nInterrupted")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
