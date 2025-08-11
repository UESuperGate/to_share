#!/usr/bin/env python3
"""
Scope Analysis API

This module provides a simple API for extracting scope information from C/C++ files.
"""

from ast_traverser import ASTTraverser
from typing import List, Dict, Any


class ScopeAnalyzer:
    """A high-level API for scope analysis in C/C++ files."""
    
    def __init__(self):
        """Initialize the scope analyzer."""
        self.traverser = ASTTraverser()
    
    def get_scopes_in_range(self, file_path: str, start_line: int, end_line: int) -> List[Dict[str, Any]]:
        """
        Get all scopes that intersect with the given line range.
        
        Args:
            file_path (str): Path to the C/C++ file
            start_line (int): Start line number (1-based)
            end_line (int): End line number (1-based, inclusive)
            
        Returns:
            List[Dict[str, Any]]: List of scope information dictionaries
        """
        return self.traverser.extract_scopes_from_file_range(file_path, start_line, end_line)
    
    def get_nested_scopes_at_line(self, file_path: str, line_number: int) -> List[Dict[str, Any]]:
        """
        Get all nested scopes containing the given line number.
        
        Args:
            file_path (str): Path to the C/C++ file
            line_number (int): Line number (1-based)
            
        Returns:
            List[Dict[str, Any]]: List of nested scope information from outermost to innermost
        """
        return self.traverser.get_nested_scopes_at_line(file_path, line_number)
    
    def get_identifiers_in_range(self, file_path: str, start_line: int, end_line: int) -> List[str]:
        """
        Get all identifiers used in the given line range.
        
        Args:
            file_path (str): Path to the C/C++ file
            start_line (int): Start line number (1-based)
            end_line (int): End line number (1-based, inclusive)
            
        Returns:
            List[str]: List of unique identifiers
        """
        return self.traverser.extract_identifiers_from_file_range(file_path, start_line, end_line)
    
    def analyze_code_context(self, file_path: str, line_number: int, context_lines: int = 5) -> Dict[str, Any]:
        """
        Analyze the context around a specific line, including scopes and identifiers.
        
        Args:
            file_path (str): Path to the C/C++ file
            line_number (int): Target line number (1-based)
            context_lines (int): Number of lines before and after to include in context
            
        Returns:
            Dict[str, Any]: Analysis results including scopes, identifiers, and context
        """
        start_line = max(1, line_number - context_lines)
        end_line = line_number + context_lines
        
        # Get nested scopes at the target line
        nested_scopes = self.get_nested_scopes_at_line(file_path, line_number)
        
        # Get scopes and identifiers in the context range
        range_scopes = self.get_scopes_in_range(file_path, start_line, end_line)
        range_identifiers = self.get_identifiers_in_range(file_path, start_line, end_line)
        
        # Read the source code for context
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            context_code = []
            for i in range(start_line - 1, min(len(lines), end_line)):
                line_num = i + 1
                prefix = ">>> " if line_num == line_number else "    "
                context_code.append(f"{prefix}{line_num:3d}: {lines[i].rstrip()}")
                
        except (FileNotFoundError, UnicodeDecodeError):
            context_code = ["Error reading file"]
        
        return {
            'target_line': line_number,
            'context_range': (start_line, end_line),
            'nested_scopes': nested_scopes,
            'range_scopes': range_scopes,
            'range_identifiers': range_identifiers,
            'context_code': context_code
        }
    
    def print_scope_hierarchy(self, scopes: List[Dict[str, Any]]) -> None:
        """
        Print scope hierarchy in a readable format.
        
        Args:
            scopes (List[Dict[str, Any]]): List of nested scopes
        """
        print("Scope Hierarchy:")
        for scope in scopes:
            indent = "  " * scope.get('depth', 0)
            name = scope.get('name', 'unnamed')
            scope_type = scope.get('type', 'unknown')
            lines = f"[Lines {scope.get('start_line', '?')}-{scope.get('end_line', '?')}]"
            print(f"{indent}{scope_type}: {name} {lines}")


def demo():
    """Demonstrate the ScopeAnalyzer API."""
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python scope_analyzer.py <file_path> <line_number>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    line_number = int(sys.argv[2])
    
    analyzer = ScopeAnalyzer()
    
    print(f"Analyzing context around line {line_number} in {file_path}")
    print("=" * 60)
    
    # Analyze context
    context = analyzer.analyze_code_context(file_path, line_number)
    
    print("\n1. Code Context:")
    print("-" * 30)
    for line in context['context_code']:
        print(line)
    
    print(f"\n2. Nested Scopes at Line {line_number}:")
    print("-" * 30)
    analyzer.print_scope_hierarchy(context['nested_scopes'])
    
    print(f"\n3. All Scopes in Range {context['context_range'][0]}-{context['context_range'][1]}:")
    print("-" * 30)
    for scope in context['range_scopes']:
        name = scope.get('name', 'unnamed')
        scope_type = scope.get('type', 'unknown')
        lines = f"[Lines {scope.get('start_line', '?')}-{scope.get('end_line', '?')}]"
        print(f"  {scope_type}: {name} {lines}")
    
    print(f"\n4. Identifiers in Context:")
    print("-" * 30)
    for i, identifier in enumerate(context['range_identifiers'], 1):
        print(f"  {i:2d}. {identifier}")


if __name__ == "__main__":
    demo()
