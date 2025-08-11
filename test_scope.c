#include <stdio.h>
#include <stdlib.h>

#define MAX_SIZE 100
#define DEBUG 1

// Global variables
int global_var = 42;
char global_array[MAX_SIZE];

// Function declaration
int calculate(int a, int b);

// Struct definition
struct Point {
    int x, y;
    double z;
};

// Typedef
typedef struct Point Point3D;

// Enum definition
enum Color {
    RED, GREEN, BLUE
};

// Global function definition
int calculate(int a, int b) {
    int result = 0;
    
    if (a > 0) {
        int temp = a * 2;
        result = temp + b;
        
        for (int i = 0; i < b; i++) {
            result += i;
        }
    } else {
        result = b - a;
    }
    
    return result;
}

// Another function with nested scopes
void complex_function(int param) {
    int local_var = param;
    
    {
        int block_var = 10;
        local_var += block_var;
        
        if (local_var > 50) {
            int nested_var = local_var / 2;
            printf("Nested value: %d\n", nested_var);
        }
    }
    
    for (int i = 0; i < param; i++) {
        int loop_var = i * 2;
        printf("Loop iteration %d: %d\n", i, loop_var);
    }
}

int main() {
    Point3D point = {1, 2, 3.14};
    enum Color color = RED;
    
    int result = calculate(global_var, 10);
    complex_function(result);
    
    return 0;
}
