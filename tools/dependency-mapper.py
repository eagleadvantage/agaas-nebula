#!/usr/bin/env python3
"""
Skill Dependency Mapper

Reads all SKILL.md files, extracts metadata (name, domains, owns),
infers dependencies based on semantic relationships, and generates
a comprehensive dependency graph with critical path analysis.

Usage:
  python3 dependency-mapper.py
  
Output:
  - config/dependency-map.json (main dependency graph)
  - Reports to stdout with summary statistics
"""

import json
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple
from collections import defaultdict
from datetime import datetime


class SkillMetadataExtractor:
    """Extracts metadata from SKILL.md files."""
    
    def __init__(self, skills_dir: Path):
        self.skills_dir = skills_dir
        self.skills = {}
        self.errors = []
    
    def extract_yaml_frontmatter(self, content: str) -> Dict:
        """Extract YAML frontmatter from markdown content."""
        match = re.match(r'^---\n([\s\S]*?)\n---', content)
        if not match:
            return {}
        
        yaml_text = match.group(1)
        metadata = {
            'name': '',
            'description': '',
            'dependencies': [],
            'domains': [],
            'owns': [],
            'author': '',
            'version': ''
        }
        
        # Simple YAML parsing (no external libs)
        lines = yaml_text.split('\n')
        i = 0
        while i < len(lines):
            line = lines[i]
            
            if line.startswith('name:'):
                metadata['name'] = line.replace('name:', '', 1).strip()
            elif line.startswith('description:'):
                metadata['description'] = line.replace('description:', '', 1).strip()
            elif line.startswith('dependencies:'):
                if '[' in line:
                    # Single-line array
                    arr_match = re.search(r'\[(.*?)\]', line)
                    if arr_match:
                        items = arr_match.group(1).split(',')
                        metadata['dependencies'] = [
                            item.strip().strip('\'"') for item in items if item.strip()
                        ]
                else:
                    # Multi-line array
                    i += 1
                    while i < len(lines) and lines[i].startswith('  - '):
                        item = lines[i].replace('  - ', '', 1).strip().strip('\'"')
                        if item:
                            metadata['dependencies'].append(item)
                        i += 1
                    i -= 1
            elif 'domains:' in line:
                if '[' in line:
                    arr_match = re.search(r'\[(.*?)\]', line)
                    if arr_match:
                        items = arr_match.group(1).split(',')
                        metadata['domains'] = [
                            item.strip().strip('\'"') for item in items if item.strip()
                        ]
                else:
                    i += 1
                    while i < len(lines) and lines[i].startswith('  - '):
                        item = lines[i].replace('  - ', '', 1).strip().strip('\'"')
                        if item:
                            metadata['domains'].append(item)
                        i += 1
                    i -= 1
            elif 'owns:' in line:
                if '[' in line:
                    arr_match = re.search(r'\[(.*?)\]', line)
                    if arr_match:
                        items = arr_match.group(1).split(',')
                        metadata['owns'] = [
                            item.strip().strip('\'"') for item in items if item.strip()
                        ]
                else:
                    i += 1
                    while i < len(lines) and lines[i].startswith('  - '):
                        item = lines[i].replace('  - ', '', 1).strip().strip('\'"')
                        if item:
                            metadata['owns'].append(item)
                        i += 1
                    i -= 1
            
            i += 1
        
        return metadata
    
    def load_all_skills(self) -> None:
        """Load metadata from all SKILL.md files."""
        skill_dirs = [
            d for d in self.skills_dir.iterdir()
            if d.is_dir() and not d.name.startswith('_')
        ]
        
        for skill_dir in sorted(skill_dirs):
            skill_name = skill_dir.name
            skill_file = skill_dir / 'SKILL.md'
            
            if not skill_file.exists():
                self.errors.append(f"Missing SKILL.md: {skill_name}")
                continue
            
            try:
                content = skill_file.read_text(encoding='utf-8')
                metadata = self.extract_yaml_frontmatter(content)
                
                if not metadata.get('name'):
                    metadata['name'] = skill_name
                
                self.skills[skill_name] = metadata
            except Exception as e:
                self.errors.append(f"Error parsing {skill_name}: {str(e)}")


class DependencyGraphBuilder:
    """Builds and analyzes the dependency graph."""
    
    # Semantic dependencies based on skill relationships and ownership
    SEMANTIC_DEPENDENCIES = {
        'autopilot': ['model-router', 'json-safe-file-writing', 'vibe-orchestrator'],
        'autopilot-taskflow': ['autopilot', 'vibe-orchestrator'],
        'vibe-orchestrator': ['model-router', 'json-safe-file-writing', 'n8n'],
        'orchestrator-taskflow': ['vibe-orchestrator', 'n8n'],
        'scout': ['exa', 'model-router', 'scout-taskflow'],
        'scout-taskflow': ['scout'],
        'coordinator': ['model-router', 'json-safe-file-writing', 'coordinator-taskflow'],
        'coordinator-taskflow': ['coordinator'],
        'messenger': ['model-router', 'json-safe-file-writing', 'messenger-taskflow'],
        'messenger-taskflow': ['messenger'],
        'n8n': ['model-router', 'json-safe-file-writing', 'workflow-debugging'],
        'workflow-debugging': [],
        'firecrawl-agent': ['firecrawl', 'model-router'],
        'exa': ['model-router'],
        'rag-anything': ['firecrawl', 'model-router'],
        'security': ['model-router'],
        'model-router': ['json-safe-file-writing'],
        'json-safe-file-writing': [],
        'atomic-file-writes': ['json-safe-file-writing'],
        'anti-runaway-loops': ['json-safe-file-writing', 'autopilot'],
        'researcher': ['model-router', 'researcher-taskflow'],
        'researcher-taskflow': ['researcher'],
        'watcher': ['model-router', 'skill-creator'],
        'skill-creator': [],
        'voice-agent': ['model-router'],
        'personal-os': ['model-router'],
    }
    
    def __init__(self, skills: Dict):
        self.skills_metadata = skills
        self.skills = {}
        self.foundational = []
        self.core_skills = []
        self.clusters = {}
    
    def build_graph(self) -> None:
        """Build the dependency graph with semantic relationships."""
        # Initialize graph structure
        for skill_name, metadata in self.skills_metadata.items():
            # Ensure all expected fields exist
            skill_entry = {
                'name': metadata.get('name', skill_name),
                'description': metadata.get('description', ''),
                'domains': metadata.get('domains', []),
                'owns': metadata.get('owns', []),
                'author': metadata.get('author', ''),
                'version': metadata.get('version', ''),
                'depends_on': [],
                'depended_on_by': []
            }
            self.skills[skill_name] = skill_entry
        
        # Apply semantic dependencies
        for skill_name, dependencies in self.SEMANTIC_DEPENDENCIES.items():
            if skill_name in self.skills:
                for dep in dependencies:
                    if dep in self.skills and dep not in self.skills[skill_name]['depends_on']:
                        self.skills[skill_name]['depends_on'].append(dep)
        
        # Build reverse dependencies
        for skill_name, skill_data in self.skills.items():
            for dep in skill_data['depends_on']:
                if skill_name not in self.skills[dep]['depended_on_by']:
                    self.skills[dep]['depended_on_by'].append(skill_name)
    
    def identify_foundational(self) -> None:
        """Identify skills with no dependencies (foundational)."""
        self.foundational = sorted([
            name for name, data in self.skills.items()
            if len(data['depends_on']) == 0
        ])
    
    def identify_core_skills(self) -> None:
        """Identify most critical skills (most depended upon)."""
        sorted_skills = sorted(
            self.skills.items(),
            key=lambda x: len(x[1]['depended_on_by']),
            reverse=True
        )
        self.core_skills = [name for name, _ in sorted_skills[:15]]
    
    def cluster_by_domain(self) -> None:
        """Group skills by domain."""
        for skill_name, skill_data in self.skills.items():
            domain = skill_data['domains'][0] if skill_data['domains'] else 'unclassified'
            if domain not in self.clusters:
                self.clusters[domain] = []
            self.clusters[domain].append(skill_name)
    
    def topological_sort(self) -> List[str]:
        """Generate topological order of skills."""
        in_degree = {s: len(self.skills[s]['depends_on']) for s in self.skills}
        queue = [s for s in self.skills if in_degree[s] == 0]
        result = []
        
        temp_graph = {s: list(self.skills[s]['depends_on']) for s in self.skills}
        
        while queue:
            skill = queue.pop(0)
            result.append(skill)
            
            for s in self.skills:
                if skill in temp_graph[s]:
                    temp_graph[s].remove(skill)
                    in_degree[s] -= 1
                    if in_degree[s] == 0:
                        queue.append(s)
        
        return result
    
    def detect_circular_dependencies(self) -> List[Tuple[str, str]]:
        """Detect any circular dependencies (should be none if graph is built correctly)."""
        cycles = []
        visited = set()
        rec_stack = set()
        
        def dfs(node, path):
            visited.add(node)
            rec_stack.add(node)
            
            for dep in self.skills[node]['depends_on']:
                if dep not in visited:
                    dfs(dep, path + [dep])
                elif dep in rec_stack:
                    cycles.append((node, dep))
            
            rec_stack.remove(node)
        
        for skill in self.skills:
            if skill not in visited:
                dfs(skill, [skill])
        
        return cycles
    
    def generate_report(self) -> Dict:
        """Generate complete dependency map report."""
        self.build_graph()
        self.identify_foundational()
        self.identify_core_skills()
        self.cluster_by_domain()
        topological_order = self.topological_sort()
        circular_deps = self.detect_circular_dependencies()
        
        return {
            'metadata': {
                'version': '1.0.0',
                'generated': datetime.now().isoformat(),
                'total_skills': len(self.skills),
                'skills_with_dependencies': len([s for s in self.skills.values() if s['depends_on']]),
                'foundational_skills_count': len(self.foundational),
                'circular_dependencies_detected': len(circular_deps) > 0
            },
            'skills': self.skills,
            'graphs': {
                'foundational': self.foundational,
                'core_skills': self.core_skills,
                'topological_order': topological_order,
                'clusters': self.clusters
            },
            'summary': {
                'domains': sorted(self.clusters.keys()),
                'total_domains': len(self.clusters),
                'skills_by_domain': {d: len(skills) for d, skills in self.clusters.items()},
                'circular_dependencies': circular_deps,
                'missing_dependencies': self._find_missing_dependencies()
            }
        }
    
    def _find_missing_dependencies(self) -> List[str]:
        """Find references to non-existent skills."""
        missing = []
        for skill_name, skill_data in self.skills.items():
            for dep in skill_data['depends_on']:
                if dep not in self.skills:
                    missing.append(f"{skill_name} depends on missing {dep}")
        return missing


def main():
    """Main entry point."""
    workspace = Path.cwd()
    skills_dir = workspace / 'skills'
    config_dir = workspace / 'config'
    
    if not skills_dir.exists():
        print(f"Error: skills directory not found at {skills_dir}")
        sys.exit(1)
    
    # Extract metadata
    print("📖 Extracting skill metadata...")
    extractor = SkillMetadataExtractor(skills_dir)
    extractor.load_all_skills()
    
    print(f"✓ Loaded {len(extractor.skills)} skills")
    if extractor.errors:
        print(f"⚠ {len(extractor.errors)} errors during parsing:")
        for error in extractor.errors[:5]:
            print(f"  - {error}")
        if len(extractor.errors) > 5:
            print(f"  ... and {len(extractor.errors) - 5} more")
    
    # Build dependency graph
    print("\n🔗 Building dependency graph...")
    builder = DependencyGraphBuilder(extractor.skills)
    report = builder.generate_report()
    
    # Save output
    config_dir.mkdir(parents=True, exist_ok=True)
    output_file = config_dir / 'dependency-map.json'
    
    with open(output_file, 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"✓ Saved dependency map to {output_file}")
    
    # Print summary
    print("\n📊 Summary:")
    print(f"  Total skills: {report['metadata']['total_skills']}")
    print(f"  Foundational skills: {report['metadata']['foundational_skills_count']}")
    print(f"  Core/critical skills: {len(report['graphs']['core_skills'])}")
    print(f"  Domains: {report['summary']['total_domains']}")
    
    if report['summary']['circular_dependencies']:
        print(f"\n⚠️  Circular dependencies detected:")
        for src, dst in report['summary']['circular_dependencies']:
            print(f"    {src} → {dst}")
    else:
        print(f"\n✓ No circular dependencies detected")
    
    if report['summary']['missing_dependencies']:
        print(f"\n⚠️  Missing dependencies:")
        for msg in report['summary']['missing_dependencies']:
            print(f"    {msg}")
    
    print(f"\nMost critical skills (most depended upon):")
    for skill in report['graphs']['core_skills'][:10]:
        count = len(report['skills'][skill]['depended_on_by'])
        print(f"  {skill}: depended on by {count} skills")
    
    print(f"\nDomains:")
    for domain in sorted(report['summary']['domains']):
        count = report['summary']['skills_by_domain'][domain]
        print(f"  {domain}: {count} skills")


if __name__ == '__main__':
    main()
