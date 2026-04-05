#!/usr/bin/env python3
"""
RDMA性能模拟程序 - ASCII图表版
基于STELLAR论文数据模型，使用ASCII字符绘制性能对比图表
无需外部库依赖
"""

class RDMA_Simulator:
    def __init__(self):
        # 基于论文数据的模型参数
        self.paper_data = {
            # 容器启动时间（秒）- 内存大小（TB）的函数
            'container_boot_time': {
                'SR_IOV': lambda mem_tb: 390 * mem_tb,  # 线性增长
                'STELLAR': lambda mem_tb: 20 * mem_tb   # 几乎常数时间
            },
            
            # RDMA带宽（Gbps）- 消息大小（MB）的函数
            'rdma_bandwidth': {
                'SR_IOV': lambda msg_mb: 393 if msg_mb < 32 else max(150, 393 - (msg_mb - 32) * 7.5),
                'STELLAR': lambda msg_mb: 393,  # 稳定带宽
                'VF_VxLAN': lambda msg_mb: 360 * 0.91  # 固定9%带宽损失
            },
            
            # 网络延迟（μs）- 虚拟化方案
            'network_latency': {
                'SR_IOV': 1.0,  # 基准
                'STELLAR': 1.0,  # 与裸金属几乎相同
                'VF_VxLAN': 1.07  # 7%延迟开销
            },
            
            # 多路径传输性能提升（%）
            'multipath_improvement': {
                'good_scheduling': 0.72,
                'random_ranking': 6.0,
                'max_improvement': 14.0
            },
            
            # 交换机队列长度降低比例（%）
            'queue_length_reduction': 90
        }
    
    def simulate_container_boot(self, memory_sizes=[0.5, 1.0, 1.5, 2.0]):
        """模拟不同内存大小下的容器启动时间"""
        results = {}
        for mem_tb in memory_sizes:
            results[mem_tb] = {
                'SR_IOV': self.paper_data['container_boot_time']['SR_IOV'](mem_tb),
                'STELLAR': self.paper_data['container_boot_time']['STELLAR'](mem_tb)
            }
        return results
    
    def simulate_bandwidth(self, message_sizes=[1, 8, 16, 32, 64, 128, 256]):
        """模拟不同消息大小下的RDMA带宽"""
        results = {}
        for msg_mb in message_sizes:
            results[msg_mb] = {
                'SR_IOV': self.paper_data['rdma_bandwidth']['SR_IOV'](msg_mb),
                'STELLAR': self.paper_data['rdma_bandwidth']['STELLAR'](msg_mb),
                'VF_VxLAN': self.paper_data['rdma_bandwidth']['VF_VxLAN'](msg_mb)
            }
        return results
    
    def simulate_latency(self):
        """模拟不同虚拟化方案的网络延迟"""
        return self.paper_data['network_latency']
    
    def simulate_multipath_performance(self):
        """模拟多路径传输的性能提升"""
        return self.paper_data['multipath_improvement']
    
    def run_comprehensive_simulation(self):
        """运行综合模拟"""
        print("=== RDMA性能模拟开始 ===")
        
        # 1. 容器启动时间模拟
        print("\n1. 容器启动时间模拟 (秒):")
        boot_results = self.simulate_container_boot()
        for mem_tb, times in boot_results.items():
            speedup = times['SR_IOV'] / times['STELLAR']
            print(f"   内存大小: {mem_tb}TB")
            print(f"     SR-IOV: {times['SR_IOV']:.1f}秒")
            print(f"     STELLAR: {times['STELLAR']:.1f}秒")
            print(f"     速度提升: {speedup:.1f}倍")
        
        # 2. RDMA带宽模拟
        print("\n2. RDMA带宽模拟 (Gbps):")
        bandwidth_results = self.simulate_bandwidth()
        for msg_mb, bandwidths in bandwidth_results.items():
            stellar_improvement = (bandwidths['STELLAR'] - bandwidths['SR_IOV']) / bandwidths['SR_IOV'] * 100
            print(f"   消息大小: {msg_mb}MB")
            print(f"     SR-IOV: {bandwidths['SR_IOV']:.1f} Gbps")
            print(f"     STELLAR: {bandwidths['STELLAR']:.1f} Gbps")
            print(f"     VF+VxLAN: {bandwidths['VF_VxLAN']:.1f} Gbps")
            print(f"     STELLAR提升: {stellar_improvement:.1f}%")
        
        # 3. 网络延迟模拟
        print("\n3. 网络延迟模拟 (相对值):")
        latency_results = self.simulate_latency()
        for scheme, latency in latency_results.items():
            print(f"   {scheme}: {latency:.2f}x (SR-IOV为基准)")
        
        # 4. 多路径性能提升
        print("\n4. 多路径传输性能提升 (%):")
        multipath_results = self.simulate_multipath_performance()
        print(f"   良好调度场景: {multipath_results['good_scheduling']:.2f}%")
        print(f"   随机排名场景: {multipath_results['random_ranking']:.2f}%")
        print(f"   最大提升: {multipath_results['max_improvement']:.2f}%")
        
        # 5. 交换机队列长度降低
        print(f"\n5. 交换机队列长度降低: {self.paper_data['queue_length_reduction']}%")
        
        print("\n=== RDMA性能模拟完成 ===")
        return {
            'boot_time': boot_results,
            'bandwidth': bandwidth_results,
            'latency': latency_results,
            'multipath': multipath_results
        }
    
    def draw_ascii_bar_chart(self, title, data, x_label, y_label, max_height=20):
        """绘制ASCII柱状图"""
        print(f"\n{title}")
        print("=" * 60)
        
        # 获取最大值
        max_value = max(data.values())
        
        # 绘制图表
        for label, value in data.items():
            # 计算柱状高度
            bar_height = int((value / max_value) * max_height) if max_value > 0 else 0
            bar = '█' * bar_height
            print(f"{label:<15} | {bar} {value:.2f}")
        
        print(f"\n{x_label:<15} | {y_label}")
    
    def draw_ascii_line_chart(self, title, data_dict, x_label, y_label, max_height=20):
        """绘制ASCII折线图"""
        print(f"\n{title}")
        print("=" * 60)
        
        # 获取所有数据点
        x_values = list(list(data_dict.values())[0].keys())
        legends = list(data_dict.keys())
        
        # 找出最大值
        max_value = 0
        for data in data_dict.values():
            current_max = max(data.values())
            if current_max > max_value:
                max_value = current_max
        
        # 绘制图表
        for y in range(max_height, 0, -1):
            line = " "
            for x in x_values:
                for legend in legends:
                    value = data_dict[legend][x]
                    bar_height = int((value / max_value) * max_height) if max_value > 0 else 0
                    if bar_height >= y:
                        line += "█"
                    else:
                        line += " "
                line += " "
            print(line)
        
        # 绘制x轴标签
        print(" " + "-" * (len(x_values) * (len(legends) + 1)))
        line = " "
        for x in x_values:
            line += f"{x:^{len(legends)}}"
            line += " "
        print(line)
        
        # 绘制图例
        print("\n图例:")
        for i, legend in enumerate(legends):
            print(f"  {chr(65 + i)}. {legend}")
        
        print(f"\n{x_label}: {x_values}")
        print(f"{y_label}: 0 - {max_value:.1f}")
    
    def generate_ascii_charts(self, results):
        """生成所有ASCII图表"""
        print("\n" + "="*80)
        print("STELLAR RDMA性能对比 - ASCII图表")
        print("="*80)
        
        # 1. 容器启动时间对比图
        boot_data = {
            'SR-IOV': {},
            'STELLAR': {}
        }
        for mem_tb, times in results['boot_time'].items():
            boot_data['SR-IOV'][mem_tb] = times['SR_IOV']
            boot_data['STELLAR'][mem_tb] = times['STELLAR']
        
        self.draw_ascii_line_chart(
            "容器启动时间对比 (秒)",
            boot_data,
            "内存大小 (TB)",
            "启动时间 (秒)"
        )
        
        # 2. RDMA带宽对比图
        bandwidth_data = {
            'SR-IOV': {},
            'STELLAR': {},
            'VF+VxLAN': {}
        }
        for msg_mb, bandwidths in results['bandwidth'].items():
            bandwidth_data['SR-IOV'][msg_mb] = bandwidths['SR_IOV']
            bandwidth_data['STELLAR'][msg_mb] = bandwidths['STELLAR']
            bandwidth_data['VF+VxLAN'][msg_mb] = bandwidths['VF_VxLAN']
        
        self.draw_ascii_line_chart(
            "RDMA带宽对比 (Gbps)",
            bandwidth_data,
            "消息大小 (MB)",
            "带宽 (Gbps)"
        )
        
        # 3. 网络延迟对比图
        self.draw_ascii_bar_chart(
            "网络延迟对比 (相对值)",
            results['latency'],
            "虚拟化方案",
            "相对延迟 (SR-IOV=1.0)"
        )
        
        # 4. 多路径性能提升图
        multipath_data = {
            '良好调度': results['multipath']['good_scheduling'],
            '随机排名': results['multipath']['random_ranking'],
            '最大提升': results['multipath']['max_improvement']
        }
        
        self.draw_ascii_bar_chart(
            "多路径传输性能提升 (%)",
            multipath_data,
            "场景",
            "性能提升 (%)"
        )

def main():
    """主函数"""
    simulator = RDMA_Simulator()
    
    print("=" * 60)
    print("RDMA性能模拟程序 - ASCII图表版")
    print("基于STELLAR论文数据模型")
    print("=" * 60)
    
    # 运行模拟
    results = simulator.run_comprehensive_simulation()
    
    # 生成ASCII图表
    simulator.generate_ascii_charts(results)
    
    # 性能总结
    print("\n" + "="*80)
    print("性能总结")
    print("="*80)
    print("✅ STELLAR在容器启动时间上比SR-IOV提升约15倍")
    print("✅ STELLAR在大消息传输时保持稳定带宽(393Gbps)")
    print("✅ STELLAR与裸金属RDMA性能几乎相同")
    print("✅ STELLAR支持多路径传输，最高提升14%的LLM训练性能")
    print("✅ STELLAR降低90%的交换机队列长度，提高网络稳定性")

if __name__ == "__main__":
    main()
