#!/usr/bin/env python3
import os
import re
import yaml
from pathlib import Path

WORKSPACE = Path.home() / '.openclaw/workspace'
SKILLS_DIR = WORKSPACE / 'skills'

def fix_frontmatter(skill_dir):
    skill_md = skill_dir / 'SKILL.md'
    if not skill_md.exists():
        return
    
    content = skill_md.read_text()
    
    # Extract frontmatter
    if not content.startswith('---'):
        # Add basic frontmatter
        name = skill_dir.name
        new_content = f"---\nname: {name}\ndescription: {name.replace('-', ' ').title()} skill.\nversion: 1.0.0\nauthor: ASA\ntrigger-phrases:\n  - \"{name.replace('-', ' ')}\"\n---\n\n{content}"
        skill_md.write_text(new_content)
        print(f"Added frontmatter to {name}")
        return
        
    try:
        fm_end = content.index('---', 3)
        fm_text = content[3:fm_end].strip()
        body = content[fm_end+3:]
    except ValueError:
        return
        
    # Fix YAML parse errors (usually unquoted strings with colons)
    lines = fm_text.split('\n')
    fixed_lines = []
    for line in lines:
        if line.startswith('description:') and not line.startswith('description: "') and not line.startswith("description: '"):
            desc = line[12:].strip()
            # Escape quotes
            desc = desc.replace('"', '\\"')
            fixed_lines.append(f'description: "{desc}"')
        else:
            fixed_lines.append(line)
            
    fm_text = '\n'.join(fixed_lines)
    
    try:
        fm = yaml.safe_load(fm_text) or {}
    except Exception as e:
        print(f"Still failed to parse {skill_dir.name}: {e}")
        return
        
    # Ensure required fields
    if 'name' not in fm:
        fm['name'] = skill_dir.name
    if 'description' not in fm:
        fm['description'] = f"{skill_dir.name.replace('-', ' ').title()} skill."
        
    # Ensure trigger phrases
    if 'trigger-phrases' not in fm or not fm['trigger-phrases']:
        fm['trigger-phrases'] = [skill_dir.name.replace('-', ' ')]
        
    # Write back
    new_fm_text = yaml.dump(fm, default_flow_style=False, sort_keys=False)
    new_content = f"---\n{new_fm_text}---\n{body}"
    skill_md.write_text(new_content)
    print(f"Fixed frontmatter for {skill_dir.name}")

for skill_dir in SKILLS_DIR.iterdir():
    if skill_dir.is_dir() and not skill_dir.name.startswith('_') and not skill_dir.name.startswith('.') and skill_dir.name != '__pycache__':
        fix_frontmatter(skill_dir)

print("Done fixing frontmatter.")
