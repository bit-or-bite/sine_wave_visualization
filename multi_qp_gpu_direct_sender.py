#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pyverbs as pv
import numpy as np
import torch
import time
import socket
import threading
import json
import requests

class MultiQPGPUDirectSender:
    def __init__(self, host='127.0.0.1', port=8888, num_qps=4, message_size=1024*1024):
        self.host = host
        self.port = port
        self.num_qps = num_qps
        self.message_size = message_size
        self.qps = []
        self.cqs = []
        self.mr = None
        self.context = None
        self.pd = None
        self.gpu_buffer = None
        self.visualization_server = 'http://localhost:5001'
        
    def setup_rdma(self):
        """初始化RDMA环境"""
        print("初始化RDMA环境...")
        
        # 创建RDMA上下文
        self.context = pv.Context('mlx5_0')
        print(f"创建上下文成功: {self.context}")
        
        # 创建保护域
        self.pd = pv.ProtectionDomain(self.context)
        print(f"创建保护域成功: {self.pd}")
        
        # 分配GPU内存
        print("分配GPU内存...")
        self.gpu_buffer = torch.zeros(self.message_size * self.num_qps, dtype=torch.float32, device='cuda')
        print(f"GPU内存分配成功: {self.gpu_buffer.shape}")
        
        # 创建内存区域（使用GPU Direct RDMA）
        self.mr = pv.MemoryRegion(
            self.pd,
            self.gpu_buffer.data_ptr(),
            self.message_size * self.num_qps,
            pv.IBV_ACCESS_LOCAL_WRITE | pv.IBV_ACCESS_REMOTE_WRITE
        )
        print(f"创建内存区域成功: {self.mr}")
        
        # 创建完成队列
        for i in range(self.num_qps):
            cq = pv.CompletionQueue(self.context, 100)
            self.cqs.append(cq)
            print(f"创建CQ {i}成功: {cq}")
        
        # 创建Queue Pairs
        for i in range(self.num_qps):
            qp_init_attr = {
                'qp_type': pv.IBV_QPT_RC,
                'send_cq': self.cqs[i],
                'recv_cq': self.cqs[i],
                'cap': {
                    'max_send_wr': 10,
                    'max_recv_wr': 10,
                    'max_send_sge': 1,
                    'max_recv_sge': 1,
                    'max_inline_data': 0
                }
            }
            qp = pv.QueuePair(self.pd, qp_init_attr)
            self.qps.append(qp)
            print(f"创建QP {i}成功: {qp}")
            
            # 初始化QP状态
            qp.init(qp_init_attr)
            print(f"QP {i}初始化成功")
    
    def connect_qps(self, peer_addr):
        """连接到接收端的QP"""
        print("连接QP到接收端...")
        
        for i, qp in enumerate(self.qps):
            # 获取本地地址信息
            local_addr = qp.query(pv.IBV_QP_ATTR_LOCAL_ADDR)
            
            # 构建连接信息
            conn_param = {
                'qp_num': qp.qp_num,
                'port_num': local_addr['port_num'],
                'gid': local_addr['gid']
            }
            
            # 发送连接请求
            qp.connect({
                'qp_num': peer_addr['qp_num'],
                'port_num': peer_addr['port_num'],
                'gid': peer_addr['gid']
            }, {
                'qp_num': conn_param['qp_num'],
                'port_num': conn_param['port_num'],
                'gid': conn_param['gid']
            })
            print(f"QP {i}连接成功")
    
    def send_data(self, qp_index, data):
        """通过指定QP发送数据"""
        if qp_index >= self.num_qps:
            raise ValueError(f"QP索引超出范围: {qp_index} >= {self.num_qps}")
        
        qp = self.qps[qp_index]
        
        # 将数据复制到GPU缓冲区
        start_offset = qp_index * self.message_size
        self.gpu_buffer[start_offset:start_offset + len(data)] = torch.tensor(data, dtype=torch.float32, device='cuda')
        
        # 准备发送请求
        sge = pv.SGE(
            addr=self.mr.lkey,
            length=len(data),
            lkey=self.mr.lkey
        )
        
        send_wr = pv.SendWR(
            wr_id=qp_index,
            sg=[sge],
            send_flags=pv.IBV_SEND_SIGNALED
        )
        
        # 发送数据
        qp.post_send(send_wr)
        
        # 等待完成
        wc = self.cqs[qp_index].poll()
        if wc.status != pv.IBV_WC_SUCCESS:
            raise RuntimeError(f"发送失败: {wc.status}")
        
        return True
    
    def run_communication(self):
        """运行通信测试"""
        print("开始通信测试...")
        
        # 生成测试数据
        test_data = np.random.rand(self.message_size // 4).astype(np.float32)
        
        for qp_index in range(self.num_qps):
            start_time = time.time()
            success = self.send_data(qp_index, test_data)
            end_time = time.time()
            
            if success:
                latency = (end_time - start_time) * 1000  # 毫秒
                throughput = (self.message_size / 1024 / 1024) / (end_time - start_time)  # MB/s
                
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
        """清理资源"""
        print("清理资源...")
        for qp in self.qps:
            qp.close()
        for cq in self.cqs:
            cq.close()
        if self.mr:
            self.mr.close()
        if self.pd:
            self.pd.close()
        if self.context:
            self.context.close()
        print("资源清理完成")

def main():
    sender = MultiQPGPUDirectSender(
        host='127.0.0.1',
        port=8888,
        num_qps=4,
        message_size=1024*1024  # 1MB
    )
    
    try:
        # 初始化RDMA
        sender.setup_rdma()
        
        # 连接到接收端
        # 这里需要从接收端获取连接信息
        # 简化版本，实际应该通过socket交换连接信息
        peer_addr = {
            'qp_num': 1234,  # 实际应该从接收端获取
            'port_num': 1,
            'gid': None  # 实际应该从接收端获取
        }
        sender.connect_qps(peer_addr)
        
        # 运行通信测试
        sender.run_communication()
        
    except Exception as e:
        print(f"发送端错误: {e}")
    finally:
        sender.cleanup()

if __name__ == "__main__":
    main()