#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版的小乌龟跑留下痕迹的程序
自动运行，展示效果
"""

import random
import time
import os

def main():
    width = 40
    height = 20
    
    # 初始化乌龟位置
    x, y = width // 2, height // 2
    direction = 0  # 0: 上, 1: 右, 2: 下, 3: 左
    
    # 痕迹记录
    trail = []
    
    # 颜色符号
    colors = ['■', '□', '▲', '△', '●', '○', '★', '☆']
    
    print("===== 小乌龟跑留下痕迹 =====")
    print("按 Ctrl+C 停止")
    print()
    
    try:
        for step in range(100):
            # 清屏
            os.system('cls' if os.name == 'nt' else 'clear')
            
            print(f"第 {step + 1}/100 步")
            
            # 创建网格
            grid = [[' ' for _ in range(width)] for _ in range(height)]
            
            # 绘制痕迹
            for i, (tx, ty) in enumerate(trail):
                if 0 <= tx < width and 0 <= ty < height:
                    grid[ty][tx] = colors[i % len(colors)]
            
            # 绘制乌龟
            if 0 <= x < width and 0 <= y < height:
                grid[y][x] = '🐢'
            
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
            
            time.sleep(0.2)
            
    except KeyboardInterrupt:
        print("\n程序已停止")

if __name__ == "__main__":
    main()
