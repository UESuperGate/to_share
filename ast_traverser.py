#!/usr/bin/env python3
"""
C/C++ AST Traverser using Tree-sitter

This module provides functionality to parse and traverse C/C++ files using tree-sitter,
extracting various code elements like functions, variables, classes, etc.
"""

import os
import sys
from typing import List, Dict, Any, Optional
import tree_sitter_c as tsc
import tree_sitter_cpp as tscpp
from tree_sitter import Language, Parser, Node


class ASTTraverser:
    """A class to traverse C/C++ Abstract Syntax Trees using tree-sitter."""
    
    def __init__(self):
        """Initialize the AST traverser with C and C++ languages."""
        self.c_language = Language(tsc.language())
        self.cpp_language = Language(tscpp.language())
        self.c_parser = Parser(self.c_language)
        self.cpp_parser = Parser(self.cpp_language)
        
    def parse_file(self, file_path: str) -> Optional[Node]:
        """
        Parse a C/C++ file and return the root AST node.
        
        Args:
            file_path (str): Path to the C/C++ file
            
        Returns:
            Optional[Node]: Root node of the AST, None if parsing fails
        """
        if not os.path.exists(file_path):
            print(f"Error: File {file_path} does not exist")
            return None
            
        # Determine language based on file extension
        ext = os.path.splitext(file_path)[1].lower()
        if ext in ['.c', '.h']:
            parser = self.c_parser
        elif ext in ['.cpp', '.cxx', '.cc', '.hpp', '.hxx']:
            parser = self.cpp_parser
        else:
            print(f"Warning: Unknown file extension {ext}, treating as C++")
            parser = self.cpp_parser
            
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                source_code = f.read()
        except UnicodeDecodeError:
            print(f"Error: Could not decode file {file_path} as UTF-8")
            return None
            
        tree = parser.parse(bytes(source_code, 'utf8'))
        return tree.root_node
    
    def traverse_ast(self, node: Node, depth: int = 0, max_depth: int = -1) -> None:
        """
        Traverse the AST and print node information.
        
        Args:
            node (Node): Current AST node
            depth (int): Current depth in the tree
            max_depth (int): Maximum depth to traverse (-1 for unlimited)
        """
        if max_depth != -1 and depth > max_depth:
            return
            
        indent = "  " * depth
        print(f"{indent}{node.type}")
        
        if node.child_count > 0:
            for child in node.children:
                self.traverse_ast(child, depth + 1, max_depth)
    
    def extract_functions(self, node: Node) -> List[Dict[str, Any]]:
        """
        Extract function definitions from the AST.
        
        Args:
            node (Node): Root AST node
            
        Returns:
            List[Dict[str, Any]]: List of function information dictionaries
        """
        functions = []
        
        def _extract_functions_recursive(current_node: Node):
            if current_node.type == 'function_definition':
                func_info = self._parse_function_definition(current_node)
                if func_info:
                    functions.append(func_info)
            
            for child in current_node.children:
                _extract_functions_recursive(child)
        
        _extract_functions_recursive(node)
        return functions
    
    def _parse_function_definition(self, node: Node) -> Optional[Dict[str, Any]]:
        """Parse a function definition node and extract information."""
        func_info = {
            'name': None,
            'return_type': None,
            'parameters': [],
            'start_line': node.start_point[0] + 1,
            'end_line': node.end_point[0] + 1,
            'start_byte': node.start_byte,
            'end_byte': node.end_byte
        }
        
        for child in node.children:
            if child.type == 'function_declarator':
                func_info.update(self._parse_function_declarator(child))
            elif child.type in ['primitive_type', 'type_identifier', 'qualified_identifier']:
                func_info['return_type'] = child.text.decode('utf8')
        
        return func_info
    
    def _parse_function_declarator(self, node: Node) -> Dict[str, Any]:
        """Parse a function declarator node."""
        info = {'name': None, 'parameters': []}
        
        for child in node.children:
            if child.type == 'identifier':
                info['name'] = child.text.decode('utf8')
            elif child.type == 'parameter_list':
                info['parameters'] = self._parse_parameter_list(child)
        
        return info
    
    def _parse_parameter_list(self, node: Node) -> List[Dict[str, str]]:
        """Parse a parameter list node."""
        parameters = []
        
        for child in node.children:
            if child.type == 'parameter_declaration':
                param_info = self._parse_parameter_declaration(child)
                if param_info:
                    parameters.append(param_info)
        
        return parameters
    
    def _parse_parameter_declaration(self, node: Node) -> Optional[Dict[str, str]]:
        """Parse a parameter declaration node."""
        param_info = {'type': None, 'name': None}
        
        for child in node.children:
            if child.type in ['primitive_type', 'type_identifier', 'qualified_identifier']:
                param_info['type'] = child.text.decode('utf8')
            elif child.type == 'identifier':
                param_info['name'] = child.text.decode('utf8')
            elif child.type == 'pointer_declarator':
                # Handle pointer types
                for subchild in child.children:
                    if subchild.type == 'identifier':
                        param_info['name'] = subchild.text.decode('utf8')
                param_info['type'] = (param_info['type'] or '') + '*'
        
        return param_info if param_info['type'] else None
    
    def extract_variables(self, node: Node) -> List[Dict[str, Any]]:
        """
        Extract variable declarations from the AST.
        
        Args:
            node (Node): Root AST node
            
        Returns:
            List[Dict[str, Any]]: List of variable information dictionaries
        """
        variables = []
        
        def _extract_variables_recursive(current_node: Node):
            if current_node.type == 'declaration':
                var_info = self._parse_variable_declaration(current_node)
                if var_info:
                    variables.extend(var_info)
            
            for child in current_node.children:
                _extract_variables_recursive(child)
        
        _extract_variables_recursive(node)
        return variables
    
    def _parse_variable_declaration(self, node: Node) -> List[Dict[str, Any]]:
        """Parse a variable declaration node."""
        variables = []
        var_type = None
        
        for child in node.children:
            if child.type in ['primitive_type', 'type_identifier', 'qualified_identifier']:
                var_type = child.text.decode('utf8')
            elif child.type == 'init_declarator':
                var_info = self._parse_init_declarator(child, var_type)
                if var_info:
                    variables.append(var_info)
            elif child.type == 'identifier':
                # Simple declaration without initialization
                variables.append({
                    'name': child.text.decode('utf8'),
                    'type': var_type,
                    'line': child.start_point[0] + 1,
                    'initialized': False
                })
        
        return variables
    
    def _parse_init_declarator(self, node: Node, var_type: str) -> Optional[Dict[str, Any]]:
        """Parse an init_declarator node."""
        var_info = {
            'name': None,
            'type': var_type,
            'line': node.start_point[0] + 1,
            'initialized': False
        }
        
        for child in node.children:
            if child.type == 'identifier':
                var_info['name'] = child.text.decode('utf8')
            elif child.type == '=':
                var_info['initialized'] = True
        
        return var_info if var_info['name'] else None
    
    def extract_classes(self, node: Node) -> List[Dict[str, Any]]:
        """
        Extract class definitions from the AST (C++ only).
        
        Args:
            node (Node): Root AST node
            
        Returns:
            List[Dict[str, Any]]: List of class information dictionaries
        """
        classes = []
        
        def _extract_classes_recursive(current_node: Node):
            if current_node.type in ['class_specifier', 'struct_specifier']:
                class_info = self._parse_class_definition(current_node)
                if class_info:
                    classes.append(class_info)
            
            for child in current_node.children:
                _extract_classes_recursive(child)
        
        _extract_classes_recursive(node)
        return classes
    
    def _parse_class_definition(self, node: Node) -> Optional[Dict[str, Any]]:
        """Parse a class definition node."""
        class_info = {
            'name': None,
            'type': node.type,
            'start_line': node.start_point[0] + 1,
            'end_line': node.end_point[0] + 1,
            'members': []
        }
        
        for child in node.children:
            if child.type == 'type_identifier':
                class_info['name'] = child.text.decode('utf8')
            elif child.type == 'field_declaration_list':
                # Parse class members
                pass  # Can be extended to parse class members
        
        return class_info if class_info['name'] else None
    
    def find_node_by_type(self, root: Node, node_type: str) -> List[Node]:
        """
        Find all nodes of a specific type in the AST.
        
        Args:
            root (Node): Root node to search from
            node_type (str): Type of node to find
            
        Returns:
            List[Node]: List of matching nodes
        """
        nodes = []
        
        def _find_recursive(node: Node):
            if node.type == node_type:
                nodes.append(node)
            
            for child in node.children:
                _find_recursive(child)
        
        _find_recursive(root)
        return nodes
    
    def get_node_text(self, node: Node, source_code: bytes) -> str:
        """
        Get the text content of a node.
        
        Args:
            node (Node): AST node
            source_code (bytes): Original source code
            
        Returns:
            str: Text content of the node
        """
        return source_code[node.start_byte:node.end_byte].decode('utf8')
    
    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """
        Perform a complete analysis of a C/C++ file.
        
        Args:
            file_path (str): Path to the C/C++ file
            
        Returns:
            Dict[str, Any]: Analysis results
        """
        root_node = self.parse_file(file_path)
        if not root_node:
            return {}
        
        # Read source code for text extraction
        with open(file_path, 'r', encoding='utf-8') as f:
            source_code = f.read().encode('utf8')
        
        analysis = {
            'file_path': file_path,
            'functions': self.extract_functions(root_node),
            'variables': self.extract_variables(root_node),
            'classes': self.extract_classes(root_node),
            'total_lines': len(source_code.decode('utf8').split('\n')),
            'ast_node_count': self._count_nodes(root_node)
        }
        
        return analysis
    
    def _count_nodes(self, node: Node) -> int:
        """Count the total number of nodes in the AST."""
        count = 1
        for child in node.children:
            count += self._count_nodes(child)
        return count
    
    def extract_identifiers_in_range(self, root_node: Node, start_line: int, end_line: int, source_code: bytes = None) -> List[str]:
        """
        Extract all identifiers used within a specific line range.
        Includes variables, functions, types, classes, constants, etc.
        Handles compound identifiers like 'obj->member' and 'obj.member' as single identifiers.
        
        Args:
            root_node (Node): Root AST node
            start_line (int): Start line number (1-based)
            end_line (int): End line number (1-based, inclusive)
            source_code (bytes): Original source code bytes (optional, used for text extraction)
            
        Returns:
            List[str]: List of unique identifiers found in the range
        """
        identifiers = set()
        processed_nodes = set()  # Track processed nodes to avoid duplicates
        
        def _is_in_range(node: Node) -> bool:
            """Check if a node is within the specified line range."""
            node_start_line = node.start_point[0] + 1  # Convert to 1-based
            node_end_line = node.end_point[0] + 1
            return not (node_end_line < start_line or node_start_line > end_line)
        
        def _extract_compound_identifier(node: Node) -> str:
            """Extract compound identifier text from complex expressions."""
            if source_code:
                text = source_code[node.start_byte:node.end_byte].decode('utf8', errors='ignore')
                # Clean up the text (remove extra whitespace)
                return ' '.join(text.split())
            else:
                return self._reconstruct_compound_identifier(node)
        
        def _reconstruct_compound_identifier(node: Node) -> str:
            """Reconstruct compound identifier from AST node structure."""
            if node.type == 'field_expression':
                # Handle obj.member or obj->member
                parts = []
                for child in node.children:
                    if child.type == 'identifier':
                        parts.append(child.text.decode('utf8'))
                    elif child.type in ['.', '->']:
                        parts.append(child.text.decode('utf8'))
                    elif child.type in ['field_expression', 'subscript_expression', 'call_expression']:
                        parts.append(_reconstruct_compound_identifier(child))
                return ''.join(parts)
            elif node.type == 'subscript_expression':
                # Handle array access like arr[index]
                parts = []
                for child in node.children:
                    if child.type == 'identifier':
                        parts.append(child.text.decode('utf8'))
                    elif child.type == '[':
                        parts.append('[')
                    elif child.type == ']':
                        parts.append(']')
                    elif child.type in ['field_expression', 'subscript_expression', 'call_expression']:
                        parts.append(_reconstruct_compound_identifier(child))
                    elif child.type in ['number_literal', 'identifier']:
                        parts.append(child.text.decode('utf8'))
                return ''.join(parts)
            elif node.type == 'qualified_identifier':
                # Handle namespace::identifier or class::member
                return node.text.decode('utf8', errors='ignore')
            else:
                return node.text.decode('utf8', errors='ignore')
        
        def _add_identifier(text: str, node_id: int = None):
            """Add identifier to set if valid."""
            if text and text.strip() and (node_id is None or node_id not in processed_nodes):
                clean_text = text.strip()
                if clean_text and not clean_text.isdigit():  # Skip pure numbers
                    identifiers.add(clean_text)
                    if node_id is not None:
                        processed_nodes.add(node_id)
        
        def _traverse_for_identifiers(node: Node):
            """Recursively traverse AST to find all types of identifiers in range."""
            if not _is_in_range(node):
                return
            
            node_id = id(node)
            
            # Handle compound expressions first (highest priority)
            if node.type in ['field_expression', 'subscript_expression']:
                compound_id = _extract_compound_identifier(node)
                _add_identifier(compound_id, node_id)
                return  # Don't traverse children to avoid duplicates
            
            elif node.type == 'qualified_identifier':
                # Handle namespace::identifier, std::cout, etc.
                qualified_id = _extract_compound_identifier(node)
                _add_identifier(qualified_id, node_id)
                return  # Don't traverse children
            
            elif node.type == 'call_expression':
                # Handle function calls and method calls
                for child in node.children:
                    if child.type == 'identifier':
                        _add_identifier(child.text.decode('utf8'))
                        break
                    elif child.type in ['field_expression', 'subscript_expression', 'qualified_identifier']:
                        compound_id = _extract_compound_identifier(child)
                        _add_identifier(compound_id)
                        break
                
                # Continue traversing arguments
                for child in node.children:
                    if child.type == 'argument_list':
                        _traverse_for_identifiers(child)
                return
            
            # Handle different types of identifiers
            elif node.type == 'identifier':
                # Check context to determine what kind of identifier this is
                parent = node.parent
                identifier_text = node.text.decode('utf8')
                
                # Skip if already processed as part of compound expression
                if node_id in processed_nodes:
                    return
                
                # Always add identifiers unless they are part of compound expressions
                # that we've already handled
                should_add = True
                if parent:
                    # Skip if parent is a compound expression we handle separately
                    if parent.type in ['field_expression', 'subscript_expression', 'qualified_identifier']:
                        should_add = False
                    # Skip if this is the function name in a call that we already handled
                    elif parent.type == 'call_expression' and node == parent.children[0]:
                        should_add = False
                
                if should_add:
                    _add_identifier(identifier_text, node_id)
            
            elif node.type == 'field_identifier':
                # Field identifiers (including method names in class definitions)
                _add_identifier(node.text.decode('utf8'), node_id)
            
            elif node.type == 'type_identifier':
                # Type names (class names, typedef names, etc.)
                _add_identifier(node.text.decode('utf8'), node_id)
            
            elif node.type == 'primitive_type':
                # Built-in types (but we'll filter these out later if they're keywords)
                _add_identifier(node.text.decode('utf8'), node_id)
            
            elif node.type == 'namespace_identifier':
                # Namespace names
                _add_identifier(node.text.decode('utf8'), node_id)
            
            elif node.type in ['class_name', 'struct_name', 'enum_name']:
                # Class/struct/enum names
                _add_identifier(node.text.decode('utf8'), node_id)
            
            # Special handling for template instantiations
            elif node.type == 'template_type':
                for child in node.children:
                    if child.type in ['type_identifier', 'identifier']:
                        _add_identifier(child.text.decode('utf8'))
            
            # Continue traversing children for other node types
            for child in node.children:
                _traverse_for_identifiers(child)
        
        _traverse_for_identifiers(root_node)
        
        # Filter out C/C++ keywords and operators
        keywords = {
            # C keywords
            'auto', 'break', 'case', 'char', 'const', 'continue', 'default', 'do',
            'double', 'else', 'enum', 'extern', 'float', 'for', 'goto', 'if',
            'int', 'long', 'register', 'return', 'short', 'signed', 'sizeof', 'static',
            'struct', 'switch', 'typedef', 'union', 'unsigned', 'void', 'volatile', 'while',
            
            # C++ additional keywords
            'alignas', 'alignof', 'and', 'and_eq', 'asm', 'bitand', 'bitor', 'bool',
            'catch', 'class', 'compl', 'const_cast', 'constexpr', 'decltype', 'delete',
            'dynamic_cast', 'explicit', 'export', 'false', 'friend', 'inline', 'mutable',
            'namespace', 'new', 'noexcept', 'not', 'not_eq', 'nullptr', 'operator', 'or',
            'or_eq', 'private', 'protected', 'public', 'reinterpret_cast', 'static_assert',
            'static_cast', 'template', 'this', 'thread_local', 'throw', 'true', 'try',
            'typeid', 'typename', 'using', 'virtual', 'wchar_t', 'xor', 'xor_eq',
            
            # Common operators and punctuation (sometimes parsed as identifiers)
            '=', '+', '-', '*', '/', '%', '==', '!=', '<', '>', '<=', '>=',
            '&&', '||', '!', '&', '|', '^', '~', '<<', '>>', '++', '--',
            '+=', '-=', '*=', '/=', '%=', '&=', '|=', '^=', '<<=', '>>=',
            '->', '.', '::', '?', ':', ';', ',', '(', ')', '[', ']', '{', '}',
            
            # Preprocessor
            'define', 'include', 'ifdef', 'ifndef', 'endif', 'pragma'
        }
        
        # Filter out keywords, empty strings, and pure numbers
        filtered_identifiers = []
        for identifier in identifiers:
            clean_id = identifier.strip()
            if (clean_id and 
                clean_id not in keywords and 
                not clean_id.isdigit() and
                not clean_id.startswith('"') and  # String literals
                not clean_id.startswith("'") and  # Character literals
                len(clean_id) > 0):
                filtered_identifiers.append(clean_id)
        
        return sorted(list(set(filtered_identifiers)))
    
    def extract_identifiers_from_file_range(self, file_path: str, start_line: int, end_line: int) -> List[str]:
        """
        Extract all identifiers from a specific line range in a file.
        
        Args:
            file_path (str): Path to the C/C++ file
            start_line (int): Start line number (1-based)
            end_line (int): End line number (1-based, inclusive)
            
        Returns:
            List[str]: List of unique identifiers found in the range
        """
        root_node = self.parse_file(file_path)
        if not root_node:
            return []
        
        # Read source code for accurate text extraction
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                source_code = f.read().encode('utf8')
        except (FileNotFoundError, UnicodeDecodeError):
            source_code = None
        
        return self.extract_identifiers_in_range(root_node, start_line, end_line, source_code)
    
    def extract_scopes_in_range(self, root_node: Node, start_line: int, end_line: int, source_code: bytes = None) -> List[Dict[str, Any]]:
        """
        Extract all scopes (functions, classes, globals, macros) that intersect with a specific line range.
        
        Args:
            root_node (Node): Root AST node
            start_line (int): Start line number (1-based)
            end_line (int): End line number (1-based, inclusive)
            source_code (bytes): Original source code bytes (optional)
            
        Returns:
            List[Dict[str, Any]]: List of scope information dictionaries
        """
        scopes = []
        
        def _is_range_intersect(scope_start: int, scope_end: int, target_start: int, target_end: int) -> bool:
            """Check if two ranges intersect."""
            return not (scope_end < target_start or scope_start > target_end)
        
        def _extract_scope_info(node: Node, scope_type: str) -> Dict[str, Any]:
            """Extract basic scope information from a node."""
            scope_info = {
                'type': scope_type,
                'name': None,
                'start_line': node.start_point[0] + 1,
                'end_line': node.end_point[0] + 1,
                'start_byte': node.start_byte,
                'end_byte': node.end_byte,
                'node_type': node.type,
                'content': None
            }
            
            if source_code:
                scope_info['content'] = source_code[node.start_byte:node.end_byte].decode('utf8', errors='ignore')
            
            return scope_info
        
        def _extract_function_scope(node: Node) -> Dict[str, Any]:
            """Extract function scope information."""
            scope_info = _extract_scope_info(node, 'function')
            
            # Extract function name and signature
            for child in node.children:
                if child.type == 'function_declarator':
                    for subchild in child.children:
                        if subchild.type == 'identifier':
                            scope_info['name'] = subchild.text.decode('utf8')
                            break
                elif child.type in ['primitive_type', 'type_identifier', 'qualified_identifier']:
                    scope_info['return_type'] = child.text.decode('utf8')
            
            return scope_info
        
        def _extract_class_scope(node: Node) -> Dict[str, Any]:
            """Extract class/struct scope information."""
            scope_info = _extract_scope_info(node, 'class' if node.type == 'class_specifier' else 'struct')
            
            # Extract class/struct name
            for child in node.children:
                if child.type == 'type_identifier':
                    scope_info['name'] = child.text.decode('utf8')
                    break
            
            return scope_info
        
        def _extract_namespace_scope(node: Node) -> Dict[str, Any]:
            """Extract namespace scope information."""
            scope_info = _extract_scope_info(node, 'namespace')
            
            # Extract namespace name
            for child in node.children:
                if child.type == 'identifier':
                    scope_info['name'] = child.text.decode('utf8')
                    break
            
            return scope_info
        
        def _extract_enum_scope(node: Node) -> Dict[str, Any]:
            """Extract enum scope information."""
            scope_info = _extract_scope_info(node, 'enum')
            
            # Extract enum name
            for child in node.children:
                if child.type == 'type_identifier':
                    scope_info['name'] = child.text.decode('utf8')
                    break
            
            return scope_info
        
        def _extract_typedef_scope(node: Node) -> Dict[str, Any]:
            """Extract typedef scope information."""
            scope_info = _extract_scope_info(node, 'typedef')
            
            # Extract typedef name (usually the last identifier)
            identifiers = []
            for child in node.children:
                if child.type == 'type_identifier' or child.type == 'identifier':
                    identifiers.append(child.text.decode('utf8'))
            
            if identifiers:
                scope_info['name'] = identifiers[-1]  # Last identifier is usually the new type name
            
            return scope_info
        
        def _extract_variable_scope(node: Node) -> List[Dict[str, Any]]:
            """Extract global variable scope information."""
            variable_scopes = []
            var_type = None
            
            # Extract type information
            for child in node.children:
                if child.type in ['primitive_type', 'type_identifier', 'qualified_identifier']:
                    var_type = child.text.decode('utf8')
                    break
            
            # Extract variable names
            for child in node.children:
                if child.type == 'init_declarator':
                    for subchild in child.children:
                        if subchild.type == 'identifier':
                            scope_info = _extract_scope_info(node, 'global_variable')
                            scope_info['name'] = subchild.text.decode('utf8')
                            scope_info['var_type'] = var_type
                            variable_scopes.append(scope_info)
                            break
                elif child.type == 'identifier':
                    scope_info = _extract_scope_info(node, 'global_variable')
                    scope_info['name'] = child.text.decode('utf8')
                    scope_info['var_type'] = var_type
                    variable_scopes.append(scope_info)
            
            return variable_scopes
        
        def _extract_macro_scope(node: Node) -> Dict[str, Any]:
            """Extract macro definition scope information."""
            scope_info = _extract_scope_info(node, 'macro')
            
            # Extract macro name
            for child in node.children:
                if child.type == 'identifier':
                    scope_info['name'] = child.text.decode('utf8')
                    break
            
            return scope_info
        
        def _traverse_for_scopes(node: Node):
            """Recursively traverse AST to find all scopes."""
            node_start_line = node.start_point[0] + 1
            node_end_line = node.end_point[0] + 1
            
            # Check if this node intersects with our target range
            if _is_range_intersect(node_start_line, node_end_line, start_line, end_line):
                
                # Function definitions
                if node.type == 'function_definition':
                    scope_info = _extract_function_scope(node)
                    scopes.append(scope_info)
                
                # Class and struct definitions
                elif node.type in ['class_specifier', 'struct_specifier']:
                    scope_info = _extract_class_scope(node)
                    scopes.append(scope_info)
                
                # Namespace definitions
                elif node.type == 'namespace_definition':
                    scope_info = _extract_namespace_scope(node)
                    scopes.append(scope_info)
                
                # Enum definitions
                elif node.type == 'enum_specifier':
                    scope_info = _extract_enum_scope(node)
                    scopes.append(scope_info)
                
                # Typedef declarations
                elif node.type == 'type_definition':
                    scope_info = _extract_typedef_scope(node)
                    scopes.append(scope_info)
                
                # Global variable declarations (only at top level)
                elif node.type == 'declaration' and node.parent and node.parent.type == 'translation_unit':
                    variable_scopes = _extract_variable_scope(node)
                    scopes.extend(variable_scopes)
                
                # Preprocessor macros
                elif node.type == 'preproc_def':
                    scope_info = _extract_macro_scope(node)
                    scopes.append(scope_info)
            
            # Continue traversing children
            for child in node.children:
                _traverse_for_scopes(child)
        
        _traverse_for_scopes(root_node)
        
        # Sort scopes by start line
        scopes.sort(key=lambda x: x['start_line'])
        
        return scopes
    
    def extract_scopes_from_file_range(self, file_path: str, start_line: int, end_line: int) -> List[Dict[str, Any]]:
        """
        Extract all scopes from a specific line range in a file.
        
        Args:
            file_path (str): Path to the C/C++ file
            start_line (int): Start line number (1-based)
            end_line (int): End line number (1-based, inclusive)
            
        Returns:
            List[Dict[str, Any]]: List of scope information dictionaries
        """
        root_node = self.parse_file(file_path)
        if not root_node:
            return []
        
        # Read source code for accurate text extraction
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                source_code = f.read().encode('utf8')
        except (FileNotFoundError, UnicodeDecodeError):
            source_code = None
        
        return self.extract_scopes_in_range(root_node, start_line, end_line, source_code)
    
    def get_nested_scopes_at_line(self, file_path: str, line_number: int) -> List[Dict[str, Any]]:
        """
        Get all nested scopes that contain a specific line number.
        This returns scopes from outermost to innermost.
        
        Args:
            file_path (str): Path to the C/C++ file
            line_number (int): Line number (1-based)
            
        Returns:
            List[Dict[str, Any]]: List of nested scope information from outermost to innermost
        """
        root_node = self.parse_file(file_path)
        if not root_node:
            return []
        
        # Read source code for accurate text extraction
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                source_code = f.read().encode('utf8')
        except (FileNotFoundError, UnicodeDecodeError):
            source_code = None
        
        nested_scopes = []
        
        def _traverse_for_nested_scopes(node: Node, depth: int = 0):
            """Recursively find nested scopes containing the target line."""
            node_start_line = node.start_point[0] + 1
            node_end_line = node.end_point[0] + 1
            
            # Check if this node contains our target line
            if node_start_line <= line_number <= node_end_line:
                
                scope_info = None
                
                # Function definitions
                if node.type == 'function_definition':
                    scope_info = {
                        'type': 'function',
                        'name': None,
                        'start_line': node_start_line,
                        'end_line': node_end_line,
                        'depth': depth,
                        'node_type': node.type
                    }
                    # Extract function name
                    for child in node.children:
                        if child.type == 'function_declarator':
                            for subchild in child.children:
                                if subchild.type == 'identifier':
                                    scope_info['name'] = subchild.text.decode('utf8')
                                    break
                
                # Class and struct definitions
                elif node.type in ['class_specifier', 'struct_specifier']:
                    scope_info = {
                        'type': 'class' if node.type == 'class_specifier' else 'struct',
                        'name': None,
                        'start_line': node_start_line,
                        'end_line': node_end_line,
                        'depth': depth,
                        'node_type': node.type
                    }
                    # Extract class/struct name
                    for child in node.children:
                        if child.type == 'type_identifier':
                            scope_info['name'] = child.text.decode('utf8')
                            break
                
                # Namespace definitions
                elif node.type == 'namespace_definition':
                    scope_info = {
                        'type': 'namespace',
                        'name': None,
                        'start_line': node_start_line,
                        'end_line': node_end_line,
                        'depth': depth,
                        'node_type': node.type
                    }
                    # Extract namespace name
                    for child in node.children:
                        if child.type == 'identifier':
                            scope_info['name'] = child.text.decode('utf8')
                            break
                
                # Compound statements (blocks)
                elif node.type == 'compound_statement':
                    scope_info = {
                        'type': 'block',
                        'name': 'block',
                        'start_line': node_start_line,
                        'end_line': node_end_line,
                        'depth': depth,
                        'node_type': node.type
                    }
                
                if scope_info:
                    nested_scopes.append(scope_info)
                
                # Continue traversing children with increased depth
                for child in node.children:
                    _traverse_for_nested_scopes(child, depth + 1)
        
        _traverse_for_nested_scopes(root_node)
        
        # Sort by depth (outermost first) and then by start line
        nested_scopes.sort(key=lambda x: (x['depth'], x['start_line']))
        
        return nested_scopes


def main():
    """Main function demonstrating the AST traverser."""
    if len(sys.argv) < 2:
        print("Usage: python ast_traverser.py <c_or_cpp_file> [start_line] [end_line]")
        print("       python ast_traverser.py <c_or_cpp_file> --scope-at-line <line_number>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    traverser = ASTTraverser()
    
    print(f"Analyzing file: {file_path}")
    print("=" * 50)
    
    # Parse the file
    root_node = traverser.parse_file(file_path)
    if not root_node:
        print("Failed to parse the file")
        sys.exit(1)
    
    # Check for scope analysis at specific line
    if len(sys.argv) == 4 and sys.argv[2] == "--scope-at-line":
        line_number = int(sys.argv[3])
        print(f"\n6. Nested Scopes at Line {line_number}:")
        print("-" * 30)
        nested_scopes = traverser.get_nested_scopes_at_line(file_path, line_number)
        for i, scope in enumerate(nested_scopes):
            indent = "  " * scope['depth']
            print(f"{indent}{scope['type']}: {scope['name']} [Lines {scope['start_line']}-{scope['end_line']}]")
        return
    
    # Check for range analysis
    if len(sys.argv) >= 4:
        start_line = int(sys.argv[2])
        end_line = int(sys.argv[3])
        
        print(f"\n6. Scopes in Range {start_line}-{end_line}:")
        print("-" * 30)
        scopes = traverser.extract_scopes_from_file_range(file_path, start_line, end_line)
        for scope in scopes:
            print(f"  {scope['type']}: {scope['name']} [Lines {scope['start_line']}-{scope['end_line']}]")
        
        print(f"\n7. Identifiers in Range {start_line}-{end_line}:")
        print("-" * 30)
        identifiers = traverser.extract_identifiers_from_file_range(file_path, start_line, end_line)
        for i, identifier in enumerate(identifiers):
            print(f"  {i+1}. {identifier}")
        return
    
    print("\n1. AST Structure (first 5 levels):")
    print("-" * 30)
    traverser.traverse_ast(root_node, max_depth=5)
    
    # Perform complete analysis
    analysis = traverser.analyze_file(file_path)
    
    print(f"\n2. Analysis Summary:")
    print("-" * 30)
    print(f"Total lines: {analysis['total_lines']}")
    print(f"AST nodes: {analysis['ast_node_count']}")
    print(f"Functions found: {len(analysis['functions'])}")
    print(f"Variables found: {len(analysis['variables'])}")
    print(f"Classes found: {len(analysis['classes'])}")
    
    print(f"\n3. Functions:")
    print("-" * 30)
    for func in analysis['functions']:
        params = ", ".join([f"{p['type']} {p['name']}" for p in func['parameters'] if p['name']])
        print(f"  {func['return_type']} {func['name']}({params}) [Lines {func['start_line']}-{func['end_line']}]")
    
    print(f"\n4. Variables:")
    print("-" * 30)
    for var in analysis['variables']:
        init_status = "initialized" if var['initialized'] else "declared"
        print(f"  {var['type']} {var['name']} ({init_status}) [Line {var['line']}]")
    
    print(f"\n5. Classes/Structs:")
    print("-" * 30)
    for cls in analysis['classes']:
        print(f"  {cls['type']}: {cls['name']} [Lines {cls['start_line']}-{cls['end_line']}]")


if __name__ == "__main__":
    main()
