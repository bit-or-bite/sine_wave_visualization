#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的小乌龟跑留下痕迹的程序
使用Python的turtle库实现
"""

import os
import turtle
import random

# 设置环境变量抑制Tk警告
os.environ['TK_SILENCE_DEPRECATION'] = '1'

def main():
    print("程序开始运行...")
    
    # 创建画布
    print("正在创建画布...")
    screen = turtle.Screen()
    screen.title("小乌龟跑留下痕迹")
    screen.bgcolor("white")
    screen.setup(width=600, height=400)
    print("画布创建成功")
    
    # 创建小乌龟
    print("正在创建小乌龟...")
    t = turtle.Turtle()
    t.shape("turtle")
    t.speed(2)  # 调整速度
    t.pensize(2)
    print("小乌龟创建成功")
    
    # 颜色列表
    colors = ["red", "blue", "green", "yellow", "purple", "orange"]
    
    print("小乌龟开始跑步了！")
    print("程序将自动演示小乌龟跑留下痕迹的效果")
    
    # 绘制一个简单的图形
    print("开始绘制正方形...")
    for i in range(4):
        # 随机选择颜色
        color = random.choice(colors)
        t.pencolor(color)
        print(f"第 {i+1} 边，颜色: {color}")
        # 前进
        t.forward(100)
        # 转弯
        t.right(90)
    
    # 绘制随机路径
    print("开始绘制随机路径...")
    t.pencolor("black")
    t.penup()
    t.goto(-100, -50)
    t.pendown()
    
    for i in range(10):  # 减少步数以便更快看到效果
        # 随机选择颜色
        color = random.choice(colors)
        t.pencolor(color)
        # 随机前进距离
        distance = random.randint(10, 30)
        print(f"第 {i+1} 步，前进 {distance} 像素，颜色: {color}")
        t.forward(distance)
        # 随机转弯
        angle = random.randint(-45, 45)
        t.right(angle)
    
    print("演示完成！")
    print("请关闭图形窗口退出程序")
    
    # 保持窗口打开
    turtle.done()

if __name__ == "__main__":
    main()
