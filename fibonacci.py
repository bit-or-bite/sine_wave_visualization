def fibonacci_iterative(n):
    """使用迭代方式计算斐波那契数列的第n项"""
    if n <= 0:
        return 0
    elif n == 1:
        return 1
    
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b

# 测试函数
if __name__ == "__main__":
    # 计算第10项斐波那契数
    result = fibonacci_iterative(10)
    print(f"第10项斐波那契数是: {result}")
    
    # 计算第20项斐波那契数
    result20 = fibonacci_iterative(20)
    print(f"第20项斐波那契数是: {result20}")
    
    # 计算第50项斐波那契数
    result50 = fibonacci_iterative(50)
    print(f"第50项斐波那契数是: {result50}")