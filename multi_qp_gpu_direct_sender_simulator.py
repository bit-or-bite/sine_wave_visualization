#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
多QP GPU Direct RDMA发送端仿真版本
无需实际RDMA硬件，使用仿真模型模拟性能
"""

import numpy as np
import time
import socket
import json
import requests
import threading

class MultiQPGPUDirectSenderSimulator:
    def __init__(self, host='127.0.0.1', port=8888, num_qps=4, message_size=1024*1024):
        self.host = host
        self.port = port
        self.num_qps = num_qps
        self.message_size = message_size
        self.visualization_server = 'http://localhost:5001'
        self.simulator = RDMA_Simulator()
        
    def setup_rdma(self):
        """初始化仿真RDMA环境"""
        print("初始化仿真RDMA环境...")
        print(f"创建 {self.num_qps} 个Queue Pair")
        print(f"分配 {self.message_size / (1024 * 1024):.1f}MB GPU内存")
        print("仿真RDMA环境初始化完成")
    
    def connect_qps(self, peer_addr):
        """连接到接收端的QP（仿真）"""
        print("连接QP到接收端...")
        for i in range(self.num_qps):
            print(f"QP {i}连接成功")
    
    def send_data(self, qp_index, data):
        """通过指定QP发送数据（仿真）"""
        if qp_index >= self.num_qps:
            raise ValueError(f"QP索引超出范围: {qp_index} >= {self.num_qps}")
        
        # 模拟延迟（基于STELLAR论文数据）
        latency_ms = self.simulator.get_latency(qp_index, self.message_size)
        
        # 模拟发送过程
        time.sleep(latency_ms / 1000)
        
        # 计算吞吐量
        throughput_mbs = (self.message_size / (1024 * 1024)) / (latency_ms / 1000)
        
        return True, latency_ms, throughput_mbs
    
    def run_communication(self):
        """运行通信测试（仿真）"""
        print("开始通信测试...")
        
        # 生成测试数据
        test_data = np.random.rand(self.message_size // 4).astype(np.float32)
        
        for qp_index in range(self.num_qps):
            start_time = time.time()
            success, latency, throughput = self.send_data(qp_index, test_data)
            end_time = time.time()
            
            if success:
                # 发送可视化数据
                self.send_visualization_data({
                    'qp_id': qp_index,
                    'operation': 'send',
                    'message_size': self.message_size,
                    'latency_ms': latency,
                    'throughput_mbs': throughput,
                    'timestamp': time.time()
                })
                
                print(f"QP {qp_index}: 发送成功 - 延迟: {latency:.3f}ms, 吞吐量: {throughput:.2f} MB/s")
    
    def send_visualization_data(self, data):
        """发送数据到可视化服务器"""
        try:
            response = requests.post(
                f"{self.visualization_server}/data",
                json=data,
                timeout=1.0
            )
            if response.status_code != 200:
                print(f"可视化数据发送失败: {response.status_code}")
        except Exception as e:
            print(f"可视化数据发送异常: {e}")
    
    def cleanup(self):
        """清理资源（仿真）"""
        print("清理资源...")
        print("资源清理完成")

class RDMA_Simulator:
    """RDMA性能模拟器"""
    def __init__(self):
        # 基于STELLAR论文的性能模型
        self.base_latency_ms = 0.5  # 基础延迟
        self.max_bandwidth_gbps = 393  # 最大带宽（来自STELLAR论文）
        
    def get_latency(self, qp_index, message_size):
        """根据QP索引和消息大小计算延迟"""
        # 基础延迟 + 消息大小相关延迟
        # 移除了基于QP索引的人为偏差，使QP性能更加均衡
        message_delay = min(message_size / (1024 * 1024) * 0.1, 1.0)  # 消息大小相关延迟
        
        return self.base_latency_ms + message_delay
    
    def get_bandwidth(self, message_size):
        """根据消息大小计算带宽"""
        if message_size < 32 * 1024 * 1024:
            return self.max_bandwidth_gbps
        else:
            # 大消息时带宽略有下降（但STELLAR保持稳定）
            return self.max_bandwidth_gbps * 0.98

def main():
    sender = MultiQPGPUDirectSenderSimulator(
        host='127.0.0.1',
        port=8888,
        num_qps=4,
        message_size=1024*1024  # 1MB
    )
    
    try:
        # 初始化仿真RDMA
        sender.setup_rdma()
        
        # 连接到接收端（仿真）
        peer_addr = {}
        sender.connect_qps(peer_addr)
        
        # 运行通信测试
        sender.run_communication()
        
    except Exception as e:
        print(f"发送端错误: {e}")
    finally:
        sender.cleanup()

if __name__ == "__main__":
    main()