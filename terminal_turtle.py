#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
终端版小乌龟跑留下痕迹的程序
在终端中使用ASCII字符显示
"""

import random
import time
import os

def main():
    print("===== 终端版小乌龟跑留下痕迹 =====")
    print("按 Ctrl+C 停止")
    print()
    
    # 画布尺寸
    width = 40
    height = 20
    
    # 初始化乌龟位置
    x, y = width // 2, height // 2
    direction = 0  # 0: 上, 1: 右, 2: 下, 3: 左
    
    # 痕迹记录
    trail = []
    
    # 颜色符号
    colors = ['■', '□', '▲', '△', '●', '○', '★', '☆']
    
    try:
        for step in range(50):
            # 清屏
            os.system('cls' if os.name == 'nt' else 'clear')
            
            print(f"第 {step + 1}/50 步")
            print(f"位置: ({x}, {y})")
            print()
            
            # 创建网格
            grid = [[' ' for _ in range(width)] for _ in range(height)]
            
            # 绘制轨迹（画笔效果）
            # 使用连续的线条表示画笔效果
            for i in range(1, len(trail)):
                prev_x, prev_y = trail[i-1]
                curr_x, curr_y = trail[i]
                
                # 绘制两点之间的连接线
                if abs(curr_x - prev_x) <= 1 and abs(curr_y - prev_y) <= 1:
                    # 邻近点，直接绘制
                    if 0 <= curr_x < width and 0 <= curr_y < height:
                        grid[curr_y][curr_x] = '█'
                else:
                    # 需要绘制斜线
                    steps = max(abs(curr_x - prev_x), abs(curr_y - prev_y))
                    if steps > 0:
                        dx = (curr_x - prev_x) / steps
                        dy = (curr_y - prev_y) / steps
                        for j in range(steps):
                            x = int(prev_x + dx * j)
                            y = int(prev_y + dy * j)
                            if 0 <= x < width and 0 <= y < height:
                                grid[y][x] = '█'
            
            # 绘制乌龟（使用单个大乌龟）
            turtle_char = '🐢'
            if 0 <= x < width and 0 <= y < height:
                grid[y][x] = turtle_char
            
            # 绘制边框
            print('+' + '-' * width + '+')
            for row in grid:
                print('|' + ''.join(row) + '|')
            print('+' + '-' * width + '+')
            
            # 保存当前位置到痕迹
            trail.append((x, y))
            
            # 随机选择动作
            action = random.choice(['move', 'left', 'right'])
            
            if action == 'move':
                # 根据方向移动
                if direction == 0:  # 上
                    y = max(0, y - 1)
                elif direction == 1:  # 右
                    x = min(width - 1, x + 1)
                elif direction == 2:  # 下
                    y = min(height - 1, y + 1)
                elif direction == 3:  # 左
                    x = max(0, x - 1)
            elif action == 'left':
                direction = (direction - 1) % 4
            elif action == 'right':
                direction = (direction + 1) % 4
            
            time.sleep(0.5)
            
    except KeyboardInterrupt:
        print("\n程序已停止")

if __name__ == "__main__":
    main()
