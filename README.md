# 多QP GPU Direct RDMA仿真系统

一个完整的多Queue Pair GPU Direct RDMA通信仿真系统，包含实时可视化功能。

## 项目简介

本项目实现了一个无需实际RDMA硬件的仿真系统，用于模拟多QP GPU Direct RDMA通信的性能和行为。系统基于STELLAR论文的数据模型，提供了实时可视化功能。

## 核心功能

### 1. RDMA性能仿真
- ✅ 基于STELLAR论文的性能模型
- ✅ 支持多Queue Pair (QP) 仿真
- ✅ 支持多接口场景对比（1、2、4个接口）
- ✅ 模拟延迟和吞吐量性能

### 2. 实时可视化
- ✅ QP状态监控卡片
- ✅ 延迟和吞吐量实时图表
- ✅ 通信流程时序图
- ✅ 性能统计分析

### 3. 系统架构
- **发送端仿真器** - 模拟数据发送行为
- **接收端仿真器** - 模拟数据接收和验证
- **多接口仿真器** - 支持多种接口配置场景
- **可视化服务器** - Flask + Socket.IO实时数据推送

## 文件结构

```
├── multi_qp_gpu_direct_sender_simulator.py  # 发送端仿真器
├── multi_qp_gpu_direct_receiver_simulator.py  # 接收端仿真器
├── multi_qp_multi_interface_simulator.py      # 多接口仿真器
├── rdma_visualization_server.py               # 可视化服务器
├── multi_qp_gpu_direct_visualization.html     # 可视化前端
├── rdma_simulator.py                          # RDMA性能模拟器
├── sine_wave_visualization.html               # 正弦函数图像化示例
└── README.md                                  # 项目说明
```

## 快速开始

### 1. 启动可视化服务器
```bash
python3 rdma_visualization_server.py
```

### 2. 启动多接口仿真器
```bash
python3 multi_qp_multi_interface_simulator.py
```

### 3. 访问可视化页面
打开浏览器访问：http://localhost:5001

## 技术栈

- **后端**: Python 3.13, Flask, Flask-SocketIO, NumPy
- **前端**: HTML5, JavaScript, Chart.js, Socket.IO客户端
- **仿真模型**: 基于STELLAR论文的数学模型

## 性能模型

系统使用基于STELLAR论文的性能模型：
- 基础延迟: 0.5ms
- 最大带宽: 393Gbps
- 支持消息大小相关延迟计算
- 支持接口竞争和性能差异模拟

## 多接口场景

系统支持三种多接口配置：
1. **1个接口** - 所有QP共享单个接口
2. **2个接口** - QP平均分配到2个接口
3. **4个接口** - 每个QP使用独立接口

## 可视化功能

- **QP状态卡片** - 显示每个QP的实时状态和性能指标
- **延迟图表** - 展示各QP延迟对比
- **吞吐量图表** - 展示各QP吞吐量对比
- **时序图** - 清晰展示通信流程（发送端↔接收端）
- **性能统计** - 提供总体性能分析

## 使用说明

1. 启动可视化服务器（端口5001）
2. 启动多接口仿真器（持续运行）
3. 打开浏览器访问可视化页面
4. 页面会自动连接Socket.IO并显示实时数据
5. 观察QP状态、性能图表和时序图的变化

## 注意事项

- 系统为纯软件仿真，无需实际RDMA硬件
- 仿真数据基于数学模型，与真实硬件可能存在差异
- 支持持续运行模式，可长时间观察性能变化
- 提供响应式设计，支持桌面和移动设备

## 许可证

MIT License

## 作者

ikick
```
