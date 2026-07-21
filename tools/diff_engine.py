#!/usr/bin/env python3
"""
Diff Engine: Myers algorithm-based diff computation with SEARCH/REPLACE format support.
Compatible with Cline's DiffComputer.ts format.
"""

from dataclasses import dataclass, field
from typing import List, Tuple, Optional
import difflib
import re


@dataclass
class DiffBlock:
    """Represents a single diff block with context."""
    before: str
    after: str
    context_before: List[str] = field(default_factory=list)
    context_after: List[str] = field(default_factory=list)
    line_number: int = 0
    search_replace_format: str = ""
    is_conflict: bool = False
    
    def to_dict(self):
        """Convert to dictionary for serialization."""
        return {
            'before': self.before,
            'after': self.after,
            'context_before': self.context_before,
            'context_after': self.context_after,
            'line_number': self.line_number,
            'search_replace_format': self.search_replace_format,
            'is_conflict': self.is_conflict
        }


class DiffEngine:
    """Computes diffs using Myers algorithm with Slack-friendly formatting."""
    
    def __init__(self, context_lines: int = 3):
        """
        Initialize diff engine.
        
        Args:
            context_lines: Number of context lines to include around changes.
        """
        self.context_lines = context_lines
    
    def compute_diff(self, before: str, after: str) -> List[DiffBlock]:
        """
        Compute diff between two text blocks using Myers algorithm (via difflib).
        
        Args:
            before: Original text
            after: Modified text
            
        Returns:
            List of DiffBlock objects representing changes.
        """
        before_lines = before.splitlines(keepends=True)
        after_lines = after.splitlines(keepends=True)
        
        # Use difflib which implements Myers algorithm
        differ = difflib.SequenceMatcher(None, before_lines, after_lines)
        
        diff_blocks = []
        
        for tag, i1, i2, j1, j2 in differ.get_opcodes():
            if tag == 'replace' or tag == 'delete' or tag == 'insert':
                # Get context
                ctx_before_start = max(0, i1 - self.context_lines)
                ctx_after_start = max(0, j1 - self.context_lines)
                ctx_before_end = min(len(before_lines), i2 + self.context_lines)
                ctx_after_end = min(len(after_lines), j2 + self.context_lines)
                
                block = DiffBlock(
                    before=''.join(before_lines[i1:i2]),
                    after=''.join(after_lines[j1:j2]),
                    context_before=before_lines[ctx_before_start:i1],
                    context_after=after_lines[ctx_after_start:j1],
                    line_number=i1 + 1,
                    is_conflict=False
                )
                
                # Generate SEARCH/REPLACE format
                block.search_replace_format = self._generate_search_replace(
                    before_lines, i1, i2, after_lines, j1, j2
                )
                
                diff_blocks.append(block)
        
        return diff_blocks
    
    def _generate_search_replace(
        self,
        before_lines: List[str],
        i1: int,
        i2: int,
        after_lines: List[str],
        j1: int,
        j2: int
    ) -> str:
        """Generate SEARCH/REPLACE format compatible with Cline."""
        # Include context in search pattern
        search_start = max(0, i1 - self.context_lines)
        search_end = min(len(before_lines), i2 + self.context_lines)
        
        search_text = ''.join(before_lines[search_start:search_end])
        replace_text = ''.join(after_lines[j1 - (i1 - search_start):j2 - (i1 - search_start)])
        
        return f"<<<<<<< SEARCH\n{search_text}=======\n{replace_text}>>>>>>> REPLACE"
    
    def parse_search_replace(self, content: str) -> List[DiffBlock]:
        """
        Parse SEARCH/REPLACE format blocks from text.
        
        Expected format:
        <<<<<<< SEARCH
        original text
        =======
        replacement text
        >>>>>>> REPLACE
        """
        blocks = []
        pattern = r'<<<<<<< SEARCH\n(.*?)\n=======\n(.*?)\n>>>>>>> REPLACE'
        
        matches = re.finditer(pattern, content, re.DOTALL)
        
        for i, match in enumerate(matches):
            search_text = match.group(1)
            replace_text = match.group(2)
            
            block = DiffBlock(
                before=search_text,
                after=replace_text,
                line_number=content[:match.start()].count('\n') + 1,
                search_replace_format=match.group(0),
                is_conflict=False
            )
            blocks.append(block)
        
        return blocks
    
    def apply_diff_blocks(self, original: str, blocks: List[DiffBlock], 
                         strict: bool = True) -> Tuple[str, bool]:
        """
        Apply diff blocks to original text.
        
        Args:
            original: Original text
            blocks: List of DiffBlock objects to apply
            strict: If True, fail on first error; if False, skip failed blocks
            
        Returns:
            Tuple of (modified_text, success_flag)
        """
        result = original
        success = True
        
        # Sort blocks by line number (reverse order to preserve indices)
        sorted_blocks = sorted(blocks, key=lambda b: b.line_number, reverse=True)
        
        for block in sorted_blocks:
            try:
                # Find the search text in the result
                idx = result.find(block.before)
                if idx == -1:
                    if strict:
                        success = False
                        break
                    else:
                        continue
                
                # Replace with after text
                result = result[:idx] + block.after + result[idx + len(block.before):]
            
            except Exception as e:
                if strict:
                    success = False
                    break
        
        return result, success
    
    def detect_conflicts(self, before: str, after: str, current: str) -> List[DiffBlock]:
        """
        Detect merge conflicts when applying changes to an updated base.
        
        Args:
            before: Original version
            after: Desired changes
            current: Current version (may have diverged)
            
        Returns:
            List of conflict blocks
        """
        conflicts = []
        
        # Check if 'before' still exists in 'current'
        if before not in current:
            conflicts.append(DiffBlock(
                before=before,
                after=after,
                is_conflict=True,
                line_number=current.find(before) + 1 if before in current else -1
            ))
        
        return conflicts


# Unit tests
def run_unit_tests():
    """Run 10 unit tests for diff engine."""
    engine = DiffEngine(context_lines=2)
    tests_passed = 0
    tests_failed = 0
    
    test_cases = [
        # Test 1: Simple single-line edit
        ("hello\nworld", "hello\nworld\n", "Simple newline"),
        # Test 2: Multi-line replacement
        ("line1\nline2\nline3", "line1\nmodified\nline3", "Multi-line"),
        # Test 3: Deletion
        ("a\nb\nc\nd", "a\nc\nd", "Deletion"),
        # Test 4: Insertion
        ("a\nc", "a\nb\nc", "Insertion"),
        # Test 5: Complex replacement
        ("def foo():\n    pass", "def foo(x):\n    return x", "Function change"),
        # Test 6: SEARCH/REPLACE format parsing
        ("<<<<<<< SEARCH\nold\n=======\nnew\n>>>>>>> REPLACE", None, "Parse SEARCH/REPLACE"),
        # Test 7: Empty lines
        ("a\n\nb", "a\n\n\nb", "Empty lines"),
        # Test 8: Whitespace changes
        ("x = 1", "x=1", "Whitespace"),
        # Test 9: Large block
        ("\n".join(["line"] * 20), "\n".join(["line"] * 19), "Large block"),
        # Test 10: No changes
        ("same", "same", "No changes"),
    ]
    
    for i, (before, after, description) in enumerate(test_cases, 1):
        try:
            if description == "Parse SEARCH/REPLACE":
                blocks = engine.parse_search_replace(before)
                assert len(blocks) == 1
                assert blocks[0].before == "old"
                assert blocks[0].after == "new"
            else:
                blocks = engine.compute_diff(before, after)
                if before == after:
                    assert len(blocks) == 0, "Expected no changes"
                else:
                    assert len(blocks) > 0, "Expected changes"
                    
                    # Test apply
                    result, success = engine.apply_diff_blocks(before, blocks)
                    if before != after:
                        assert success, f"Failed to apply diff for {description}"
            
            print(f"✓ Test {i}: {description}")
            tests_passed += 1
        except Exception as e:
            print(f"✗ Test {i}: {description} - {e}")
            tests_failed += 1
    
    print(f"\nTests: {tests_passed} passed, {tests_failed} failed")
    return tests_failed == 0


if __name__ == "__main__":
    success = run_unit_tests()
    exit(0 if success else 1)
