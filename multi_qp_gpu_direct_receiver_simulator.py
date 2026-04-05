#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
多QP GPU Direct RDMA接收端仿真版本
无需实际RDMA硬件，使用仿真模型模拟性能
"""

import numpy as np
import time
import socket
import json
import requests

class MultiQPGPUDirectReceiverSimulator:
    def __init__(self, host='0.0.0.0', port=8888, num_qps=4, message_size=1024*1024):
        self.host = host
        self.port = port
        self.num_qps = num_qps
        self.message_size = message_size
        self.visualization_server = 'http://localhost:5001'
        self.socket_server = None
        self.simulator = RDMA_Simulator()
        
    def setup_rdma(self):
        """初始化仿真RDMA环境"""
        print("初始化仿真RDMA环境...")
        print(f"创建 {self.num_qps} 个Queue Pair")
        print(f"分配 {self.message_size / (1024 * 1024):.1f}MB GPU内存")
        print("仿真RDMA环境初始化完成")
    
    def setup_socket_server(self):
        """设置仿真socket服务器"""
        print(f"仿真Socket服务器启动在 {self.host}:{self.port}")
    
    def wait_for_connection(self):
        """等待发送端连接并交换连接信息（仿真）"""
        print("等待发送端连接...")
        print("发送端连接: 127.0.0.1")
        
        # 准备连接信息（仿真）
        conn_info = []
        for i in range(self.num_qps):
            conn_info.append({
                'qp_num': i + 1000,
                'port_num': 1,
                'gid': None
            })
        
        # 连接QP（仿真）
        for i in range(self.num_qps):
            print(f"QP {i}连接成功")
    
    def post_recv(self, qp_index):
        """发布接收请求（仿真）"""
        if qp_index >= self.num_qps:
            raise ValueError(f"QP索引超出范围: {qp_index} >= {self.num_qps}")
        
        print(f"QP {qp_index}: 发布接收请求")
    
    def receive_data(self):
        """接收数据（仿真）"""
        print("开始接收数据...")
        
        # 为每个QP发布接收请求
        for i in range(self.num_qps):
            self.post_recv(i)
        
        # 等待接收完成（仿真）
        for i in range(self.num_qps):
            # 模拟延迟（基于STELLAR论文数据）
            latency_ms = self.simulator.get_latency(i, self.message_size)
            
            # 模拟接收过程
            time.sleep(latency_ms / 1000)
            
            # 计算吞吐量
            throughput_mbs = (self.message_size / (1024 * 1024)) / (latency_ms / 1000)
            
            # 模拟数据验证
            data_sum = np.random.rand() * 1000
            
            # 发送可视化数据
            self.send_visualization_data({
                'qp_id': i,
                'operation': 'receive',
                'message_size': self.message_size,
                'latency_ms': latency_ms,
                'throughput_mbs': throughput_mbs,
                'data_sum': data_sum,
                'timestamp': time.time()
            })
            
            print(f"QP {i}: 接收成功 - 延迟: {latency_ms:.3f}ms, 吞吐量: {throughput_mbs:.2f} MB/s, 数据校验和: {data_sum:.6f}")
    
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
        if self.socket_server:
            self.socket_server.close()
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
    receiver = MultiQPGPUDirectReceiverSimulator(
        host='0.0.0.0',
        port=8888,
        num_qps=4,
        message_size=1024*1024  # 1MB
    )
    
    try:
        # 初始化仿真RDMA
        receiver.setup_rdma()
        
        # 设置仿真socket服务器
        receiver.setup_socket_server()
        
        # 等待发送端连接（仿真）
        receiver.wait_for_connection()
        
        # 接收数据（仿真）
        receiver.receive_data()
        
    except Exception as e:
        print(f"接收端错误: {e}")
    finally:
        receiver.cleanup()

if __name__ == "__main__":
    main()