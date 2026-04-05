#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ASCII版本的小乌龟跑留下痕迹的程序
不需要图形界面，在终端中运行
"""

import random
import time
import os

class ASCIITurtle:
    def __init__(self, width=40, height=20):
        self.width = width
        self.height = height
        self.x = width // 2
        self.y = height // 2
        self.direction = 0  # 0: 上, 1: 右, 2: 下, 3: 左
        self.trail = []
        self.colors = ['■', '□', '▲', '△', '●', '○', '★', '☆']
        self.color_index = 0
        
    def clear_screen(self):
        """清屏"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def draw_grid(self):
        """绘制网格"""
        grid = [[' ' for _ in range(self.width)] for _ in range(self.height)]
        
        # 绘制痕迹
        for i, (x, y) in enumerate(self.trail):
            if 0 <= x < self.width and 0 <= y < self.height:
                grid[y][x] = self.colors[i % len(self.colors)]
        
        # 绘制小乌龟
        if 0 <= self.x < self.width and 0 <= self.y < self.height:
            turtle_chars = ['🐢', '🐢', '🐢', '🐢']  # 各个方向的乌龟
            grid[self.y][self.x] = turtle_chars[self.direction]
        
        # 绘制边框
        print('+' + '-' * self.width + '+')
        for row in grid:
            print('|' + ''.join(row) + '|')
        print('+' + '-' * self.width + '+')
    
    def move(self):
        """移动乌龟"""
        # 保存当前位置到痕迹
        self.trail.append((self.x, self.y))
        
        # 根据方向移动
        if self.direction == 0:  # 上
            self.y = max(0, self.y - 1)
        elif self.direction == 1:  # 右
            self.x = min(self.width - 1, self.x + 1)
        elif self.direction == 2:  # 下
            self.y = min(self.height - 1, self.y + 1)
        elif self.direction == 3:  # 左
            self.x = max(0, self.x - 1)
    
    def turn_left(self):
        """向左转"""
        self.direction = (self.direction - 1) % 4
    
    def turn_right(self):
        """向右转"""
        self.direction = (self.direction + 1) % 4
    
    def change_color(self):
        """改变颜色"""
        self.color_index = (self.color_index + 1) % len(self.colors)
    
    def auto_move(self, steps=50):
        """自动移动"""
        for step in range(steps):
            self.clear_screen()
            print(f"小乌龟自动移动中... 第 {step + 1}/{steps} 步")
            print("按 Ctrl+C 停止")
            
            # 随机选择动作
            action = random.choice(['move', 'left', 'right', 'color'])
            
            if action == 'move':
                self.move()
            elif action == 'left':
                self.turn_left()
            elif action == 'right':
                self.turn_right()
            elif action == 'color':
                self.change_color()
            
            self.draw_grid()
            time.sleep(0.3)
    
    def manual_control(self):
        """手动控制"""
        print("开始手动控制小乌龟！")
        print("控制说明：")
        print("  w - 向前移动")
        print("  a - 向左转")
        print("  d - 向右转")
        print("  c - 改变颜色")
        print("  q - 退出")
        print()
        
        while True:
            self.clear_screen()
            self.draw_grid()
            
            try:
                # 获取用户输入
                import sys
                import select
                
                print("输入命令 (w/a/d/c/q): ", end='', flush=True)
                
                # 非阻塞输入
                rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
                if rlist:
                    key = sys.stdin.read(1).lower()
                    
                    if key == 'w':
                        self.move()
                    elif key == 'a':
                        self.turn_left()
                    elif key == 'd':
                        self.turn_right()
                    elif key == 'c':
                        self.change_color()
                    elif key == 'q':
                        print("程序已退出")
                        break
                
            except KeyboardInterrupt:
                print("\n程序已退出")
                break

def main():
    turtle = ASCIITurtle(width=50, height=20)
    
    print("===== 小乌龟跑留下痕迹 =====")
    print("1. 自动模式")
    print("2. 手动控制")
    
    try:
        choice = input("请选择模式 (1/2): ")
        
        if choice == '1':
            turtle.auto_move(steps=100)
        elif choice == '2':
            turtle.manual_control()
        else:
            print("无效的选择")
            
    except KeyboardInterrupt:
        print("\n程序已退出")

if __name__ == "__main__":
    main()
