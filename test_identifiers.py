#!/usr/bin/env python3
"""
测试 AST Traverser 的 identifier 提取功能
"""

from to_share.ast_traverser import ASTTraverser


def test_identifier_extraction():
    """测试 identifier 提取功能"""
    traverser = ASTTraverser()
    file_path = "example.cpp"
    
    print("🔍 测试 identifier 提取功能")
    print("=" * 50)
    
    # 测试不同的行范围
    test_ranges = [
        (1, 10, "文件头部 - 包含和全局变量"),
        (20, 30, "Calculator 类的部分方法"),
        (45, 55, "函数实现部分"),
        (63, 75, "main 函数开始部分"),
        (85, 95, "循环和条件语句部分"),
        (6, 6, "单行测试 - global_count 变量声明"),
        (48, 49, "print_message 函数体")
    ]
    
    for start_line, end_line, description in test_ranges:
        print(f"\n📍 行范围 {start_line}-{end_line} ({description}):")
        print("-" * 40)
        
        identifiers = traverser.extract_identifiers_from_file_range(
            file_path, start_line, end_line
        )
        
        if identifiers:
            print(f"找到 {len(identifiers)} 个 identifier:")
            for i, identifier in enumerate(identifiers, 1):
                print(f"  {i}. {identifier}")
        else:
            print("  未找到 identifier")
    
    # 演示具体的复合 identifier 测试
    print(f"\n🔬 详细分析特定代码段:")
    print("=" * 50)
    
    # 分析包含复合表达式的代码段
    compound_test_ranges = [
        (32, 34, "display_result 方法 - 包含 std::cout 和成员访问"),
        (73, 76, "Calculator 对象使用 - 包含方法调用"),
        (90, 95, "数组访问和条件判断")
    ]
    
    for start_line, end_line, description in compound_test_ranges:
        print(f"\n📊 {description} (行 {start_line}-{end_line}):")
        identifiers = traverser.extract_identifiers_from_file_range(
            file_path, start_line, end_line
        )
        
        # 显示原始代码
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                print("代码内容:")
                for i in range(start_line-1, min(end_line, len(lines))):
                    print(f"  {i+1:2d}: {lines[i].rstrip()}")
        except:
            pass
        
        print(f"\n提取的 identifiers ({len(identifiers)} 个):")
        for identifier in identifiers:
            print(f"  • {identifier}")


def test_with_c_file():
    """测试 C 文件的 identifier 提取"""
    traverser = ASTTraverser()
    file_path = "example.c"
    
    print(f"\n🔧 测试 C 文件 identifier 提取:")
    print("=" * 50)
    
    # 测试 C 文件的特定范围
    c_test_ranges = [
        (30, 40, "create_point 函数 - 包含指针操作"),
        (45, 55, "main 函数 - 包含数组和函数调用")
    ]
    
    for start_line, end_line, description in c_test_ranges:
        print(f"\n📍 {description} (行 {start_line}-{end_line}):")
        identifiers = traverser.extract_identifiers_from_file_range(
            file_path, start_line, end_line
        )
        
        if identifiers:
            for identifier in identifiers:
                print(f"  • {identifier}")
        else:
            print("  未找到 identifier")


if __name__ == "__main__":
    test_identifier_extraction()
    # test_with_c_file()
