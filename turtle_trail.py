#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小乌龟跑留下痕迹的程序
使用Python的turtle库实现
"""

import os
import turtle
import random
import time

# 设置环境变量抑制Tk警告
os.environ['TK_SILENCE_DEPRECATION'] = '1'

def turtle_trail():
    # 创建画布
    screen = turtle.Screen()
    screen.title("小乌龟跑留下痕迹")
    screen.bgcolor("white")
    screen.setup(width=800, height=600)
    
    # 创建小乌龟
    t = turtle.Turtle()
    t.shape("turtle")
    t.speed(3)
    t.pensize(3)
    
    # 颜色列表
    colors = ["red", "blue", "green", "yellow", "purple", "orange", "cyan", "magenta"]
    
    print("小乌龟开始跑步了！")
    print("按空格键改变颜色")
    print("按方向键控制小乌龟移动")
    print("按q键退出")
    
    # 空格键改变颜色
    def change_color():
        t.pencolor(random.choice(colors))
        print(f"颜色已改变为: {t.pencolor()}")
    
    # 方向键控制移动
    def move_forward():
        t.forward(20)
    
    def move_backward():
        t.backward(20)
    
    def turn_left():
        t.left(30)
    
    def turn_right():
        t.right(30)
    
    # 退出程序
    def quit_program():
        screen.bye()
        print("程序已退出")
    
    # 绑定键盘事件
    screen.onkeypress(change_color, "space")
    screen.onkeypress(move_forward, "Up")
    screen.onkeypress(move_backward, "Down")
    screen.onkeypress(turn_left, "Left")
    screen.onkeypress(turn_right, "Right")
    screen.onkeypress(quit_program, "q")
    
    # 开始监听键盘事件
    screen.listen()
    
    # 自动移动模式（可选）
    def auto_move():
        for _ in range(100):
            # 随机选择移动方向
            direction = random.choice(["forward", "left", "right"])
            
            if direction == "forward":
                t.forward(random.randint(10, 50))
            elif direction == "left":
                t.left(random.randint(10, 90))
            elif direction == "right":
                t.right(random.randint(10, 90))
            
            # 随机改变颜色
            if random.random() < 0.1:
                t.pencolor(random.choice(colors))
            
            time.sleep(0.1)
        
        print("自动移动完成")
    
    # 询问用户是否开启自动移动
    auto_mode = input("是否开启自动移动模式？(y/n): ").lower()
    if auto_mode == 'y':
        print("小乌龟开始自动跑步...")
        auto_move()
    
    # 保持窗口打开
    turtle.done()

if __name__ == "__main__":
    turtle_trail()
