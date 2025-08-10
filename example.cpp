#include <iostream>
#include <string>
#include <vector>

// 全局变量
int global_count = 0;
const char* message = "Hello World";

// 函数声明
void print_message();
int calculate_sum(int a, int b);

// 类定义
class Calculator {
private:
    double result;
    std::string name;

public:
    Calculator(const std::string& calc_name) : name(calc_name), result(0.0) {}
    
    double add(double x, double y) {
        result = x + y;
        return result;
    }
    
    double multiply(double x, double y) {
        result = x * y;
        return result;
    }
    
    void display_result() {
        std::cout << "Calculator " << name << " result: " << result << std::endl;
    }
};

// 结构体定义
struct Point {
    int x;
    int y;
    
    Point(int px, int py) : x(px), y(py) {}
};

// 函数实现
void print_message() {
    std::cout << message << std::endl;
    global_count++;
}

int calculate_sum(int a, int b) {
    int local_var = 10;
    int sum = a + b + local_var;
    return sum;
}

// 模板函数
template<typename T>
T find_max(T a, T b) {
    return (a > b) ? a : b;
}

int main() {
    // 局部变量
    int num1 = 5, num2 = 3;
    double x = 2.5, y = 3.7;
    
    // 调用函数
    print_message();
    int sum = calculate_sum(num1, num2);
    
    // 使用类
    Calculator calc("MyCalc");
    double add_result = calc.add(x, y);
    calc.display_result();
    
    // 使用结构体
    Point p1(10, 20);
    Point p2(30, 40);
    
    // 使用模板函数
    int max_int = find_max(num1, num2);
    double max_double = find_max(x, y);
    
    // 数组和向量
    int numbers[5] = {1, 2, 3, 4, 5};
    std::vector<std::string> words = {"hello", "world", "tree", "sitter"};
    
    // 控制结构
    for (int i = 0; i < 5; i++) {
        if (numbers[i] % 2 == 0) {
            std::cout << numbers[i] << " is even" << std::endl;
        } else {
            std::cout << numbers[i] << " is odd" << std::endl;
        }
    }
    
    return 0;
}
