#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
多QP多接口RDMA仿真器
支持4个QP over到1、2、4个网络接口的三种场景对比
"""

import numpy as np
import time
import json
import requests

class MultiInterfaceRDMSimulator:
    def __init__(self, num_interfaces=1, num_qps=4, message_size=1024*1024):
        self.num_interfaces = num_interfaces
        self.num_qps = num_qps
        self.message_size = message_size
        self.visualization_server = 'http://localhost:5001'
        self.simulator = RDMSimulator()
        
        # 分配QP到接口的映射
        self.qp_to_interface = self._allocate_qps_to_interfaces()
    
    def _allocate_qps_to_interfaces(self):
        """分配QP到不同接口"""
        qp_to_interface = {}
        for qp_id in range(self.num_qps):
            # 根据接口数量分配QP
            if self.num_interfaces == 1:
                qp_to_interface[qp_id] = 0  # 所有QP都使用接口0
            elif self.num_interfaces == 2:
                qp_to_interface[qp_id] = qp_id % 2  # QP0-1使用接口0，QP2-3使用接口1
            elif self.num_interfaces == 4:
                qp_to_interface[qp_id] = qp_id  # 每个QP使用独立接口
            else:
                qp_to_interface[qp_id] = qp_id % self.num_interfaces
        return qp_to_interface
    
    def setup_rdma(self):
        """初始化仿真RDMA环境"""
        print(f"初始化多接口RDMA环境...")
        print(f"接口数量: {self.num_interfaces}")
        print(f"QP数量: {self.num_qps}")
        print(f"QP到接口映射: {self.qp_to_interface}")
        print(f"分配 {self.message_size / (1024 * 1024):.1f}MB GPU内存")
        print("仿真RDMA环境初始化完成")
    
    def get_interface_latency(self, interface_id):
        """获取接口延迟（模拟不同接口的性能差异）"""
        # 模拟接口间的微小差异
        interface_overhead = interface_id * 0.01  # 每个接口增加0.01ms延迟
        return interface_overhead
    
    def send_data(self, qp_index):
        """通过指定QP发送数据"""
        if qp_index >= self.num_qps:
            raise ValueError(f"QP索引超出范围: {qp_index} >= {self.num_qps}")
        
        interface_id = self.qp_to_interface[qp_index]
        
        # 基础延迟
        base_latency = self.simulator.get_latency(qp_index, self.message_size)
        
        # 接口延迟
        interface_latency = self.get_interface_latency(interface_id)
        
        # 接口竞争延迟（多QP共享接口时的竞争）
        interfaces_qp_count = {}
        for qp_id, if_id in self.qp_to_interface.items():
            interfaces_qp_count[if_id] = interfaces_qp_count.get(if_id, 0) + 1
        
        contention_factor = interfaces_qp_count[interface_id] - 1
        contention_latency = contention_factor * 0.02  # 每个共享QP增加0.02ms延迟
        
        total_latency = base_latency + interface_latency + contention_latency
        
        # 模拟发送过程
        time.sleep(total_latency / 1000)
        
        # 计算吞吐量
        throughput_mbs = (self.message_size / (1024 * 1024)) / (total_latency / 1000)
        
        return True, total_latency, throughput_mbs, interface_id
    
    def receive_data(self, qp_index):
        """接收数据"""
        if qp_index >= self.num_qps:
            raise ValueError(f"QP索引超出范围: {qp_index} >= {self.num_qps}")
        
        interface_id = self.qp_to_interface[qp_index]
        
        # 基础延迟
        base_latency = self.simulator.get_latency(qp_index, self.message_size)
        
        # 接口延迟
        interface_latency = self.get_interface_latency(interface_id)
        
        # 接口竞争延迟
        interfaces_qp_count = {}
        for qp_id, if_id in self.qp_to_interface.items():
            interfaces_qp_count[if_id] = interfaces_qp_count.get(if_id, 0) + 1
        
        contention_factor = interfaces_qp_count[interface_id] - 1
        contention_latency = contention_factor * 0.02
        
        total_latency = base_latency + interface_latency + contention_latency
        
        # 模拟接收过程
        time.sleep(total_latency / 1000)
        
        # 计算吞吐量
        throughput_mbs = (self.message_size / (1024 * 1024)) / (total_latency / 1000)
        
        # 模拟数据验证
        data_sum = np.random.rand() * 1000
        
        return True, total_latency, throughput_mbs, interface_id, data_sum
    
    def run_simulation(self):
        """运行多接口仿真"""
        print(f"\n=== 开始多接口仿真 ({self.num_interfaces}个接口) ===")
        
        # 发送数据
        for qp_index in range(self.num_qps):
            success, latency, throughput, interface_id = self.send_data(qp_index)
            
            if success:
                # 发送可视化数据
                self.send_visualization_data({
                    'qp_id': qp_index,
                    'operation': 'send',
                    'message_size': self.message_size,
                    'latency_ms': latency,
                    'throughput_mbs': throughput,
                    'interface_id': interface_id,
                    'timestamp': time.time()
                })
                
                print(f"QP {qp_index} (接口{interface_id}): 发送成功 - 延迟: {latency:.3f}ms, 吞吐量: {throughput:.2f} MB/s")
        
        # 接收数据
        for qp_index in range(self.num_qps):
            success, latency, throughput, interface_id, data_sum = self.receive_data(qp_index)
            
            if success:
                # 发送可视化数据
                self.send_visualization_data({
                    'qp_id': qp_index,
                    'operation': 'receive',
                    'message_size': self.message_size,
                    'latency_ms': latency,
                    'throughput_mbs': throughput,
                    'interface_id': interface_id,
                    'data_sum': data_sum,
                    'timestamp': time.time()
                })
                
                print(f"QP {qp_index} (接口{interface_id}): 接收成功 - 延迟: {latency:.3f}ms, 吞吐量: {throughput:.2f} MB/s")
        
        print(f"=== 多接口仿真完成 ({self.num_interfaces}个接口) ===")
    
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

class RDMSimulator:
    """RDMA性能模拟器"""
    def __init__(self):
        # 基于STELLAR论文的性能模型
        self.base_latency_ms = 0.5  # 基础延迟
        self.max_bandwidth_gbps = 393  # 最大带宽（来自STELLAR论文）
        
    def get_latency(self, qp_index, message_size):
        """根据QP索引和消息大小计算延迟"""
        # 基础延迟 + 消息大小相关延迟
        message_delay = min(message_size / (1024 * 1024) * 0.1, 1.0)  # 消息大小相关延迟
        
        return self.base_latency_ms + message_delay
    
    def get_bandwidth(self, message_size):
        """根据消息大小计算带宽"""
        if message_size < 32 * 1024 * 1024:
            return self.max_bandwidth_gbps
        else:
            # 大消息时带宽略有下降（但STELLAR保持稳定）
            return self.max_bandwidth_gbps * 0.98

def run_all_scenarios():
    """运行所有场景的对比测试"""
    scenarios = [1, 2, 4]  # 1、2、4个接口
    
    print("启动持续仿真模式...")
    try:
        while True:
            for num_interfaces in scenarios:
                simulator = MultiInterfaceRDMSimulator(
                    num_interfaces=num_interfaces,
                    num_qps=4,
                    message_size=1024*1024  # 1MB
                )
                
                simulator.setup_rdma()
                simulator.run_simulation()
                time.sleep(2)  # 场景间隔
    except KeyboardInterrupt:
        print("\n仿真已停止")

if __name__ == "__main__":
    run_all_scenarios()