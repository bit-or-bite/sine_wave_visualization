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

class MultiQPGPUDirectReceiver:
    def __init__(self, host='0.0.0.0', port=8888, num_qps=4, message_size=1024*1024):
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
        self.socket_server = None
        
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
    
    def setup_socket_server(self):
        """设置socket服务器用于交换连接信息"""
        self.socket_server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket_server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.socket_server.bind((self.host, self.port))
        self.socket_server.listen(1)
        print(f"Socket服务器启动在 {self.host}:{self.port}")
    
    def wait_for_connection(self):
        """等待发送端连接并交换连接信息"""
        print("等待发送端连接...")
        conn, addr = self.socket_server.accept()
        print(f"发送端连接: {addr}")
        
        # 准备连接信息
        conn_info = []
        for i, qp in enumerate(self.qps):
            local_addr = qp.query(pv.IBV_QP_ATTR_LOCAL_ADDR)
            conn_info.append({
                'qp_num': qp.qp_num,
                'port_num': local_addr['port_num'],
                'gid': local_addr['gid']
            })
        
        # 发送连接信息
        conn.sendall(json.dumps(conn_info).encode())
        
        # 接收发送端连接信息
        peer_info = json.loads(conn.recv(4096).decode())
        
        # 连接QP
        for i, qp in enumerate(self.qps):
            qp.connect({
                'qp_num': peer_info[i]['qp_num'],
                'port_num': peer_info[i]['port_num'],
                'gid': peer_info[i]['gid']
            }, {
                'qp_num': conn_info[i]['qp_num'],
                'port_num': conn_info[i]['port_num'],
                'gid': conn_info[i]['gid']
            })
            print(f"QP {i}连接成功")
        
        conn.close()
    
    def post_recv(self, qp_index):
        """发布接收请求"""
        if qp_index >= self.num_qps:
            raise ValueError(f"QP索引超出范围: {qp_index} >= {self.num_qps}")
        
        qp = self.qps[qp_index]
        start_offset = qp_index * self.message_size
        
        # 准备接收请求
        sge = pv.SGE(
            addr=self.mr.lkey,
            length=self.message_size,
            lkey=self.mr.lkey
        )
        
        recv_wr = pv.RecvWR(
            wr_id=qp_index,
            sg=[sge]
        )
        
        # 发布接收请求
        qp.post_recv(recv_wr)
    
    def receive_data(self):
        """接收数据"""
        print("开始接收数据...")
        
        # 为每个QP发布接收请求
        for i in range(self.num_qps):
            self.post_recv(i)
        
        # 等待接收完成
        for i in range(self.num_qps):
            start_time = time.time()
            wc = self.cqs[i].poll()
            
            if wc.status != pv.IBV_WC_SUCCESS:
                raise RuntimeError(f"接收失败: {wc.status}")
            
            end_time = time.time()
            latency = (end_time - start_time) * 1000  # 毫秒
            throughput = (self.message_size / 1024 / 1024) / (end_time - start_time)  # MB/s
            
            # 验证数据
            start_offset = i * self.message_size
            received_data = self.gpu_buffer[start_offset:start_offset + self.message_size // 4]
            data_sum = received_data.sum().item()
            
            # 发送可视化数据
            self.send_visualization_data({
                'qp_id': i,
                'operation': 'receive',
                'message_size': self.message_size,
                'latency_ms': latency,
                'throughput_mbs': throughput,
                'data_sum': data_sum,
                'timestamp': time.time()
            })
            
            print(f"QP {i}: 接收成功 - 延迟: {latency:.3f}ms, 吞吐量: {throughput:.2f} MB/s, 数据校验和: {data_sum:.6f}")
    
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
        if self.socket_server:
            self.socket_server.close()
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
    receiver = MultiQPGPUDirectReceiver(
        host='0.0.0.0',
        port=8888,
        num_qps=4,
        message_size=1024*1024  # 1MB
    )
    
    try:
        # 初始化RDMA
        receiver.setup_rdma()
        
        # 设置socket服务器
        receiver.setup_socket_server()
        
        # 等待发送端连接
        receiver.wait_for_connection()
        
        # 接收数据
        receiver.receive_data()
        
    except Exception as e:
        print(f"接收端错误: {e}")
    finally:
        receiver.cleanup()

if __name__ == "__main__":
    main()