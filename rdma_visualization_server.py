#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from flask import Flask, request, jsonify, send_file
from flask_socketio import SocketIO, emit
import json
import threading
import time
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'rdma_visualization_secret_key'
socketio = SocketIO(app, cors_allowed_origins="*")

# 存储所有连接的客户端
clients = []
# 存储历史数据
history_data = []

@app.route('/data', methods=['POST'])
def receive_data():
    """接收来自发送端和接收端的数据"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data received'}), 400
        
        # 添加时间戳
        data['timestamp'] = time.time()
        
        # 存储历史数据
        history_data.append(data)
        
        # 通过WebSocket广播数据给所有客户端
        socketio.emit('data', data)
        
        return jsonify({'status': 'success'}), 200
    except Exception as e:
        print(f"Error receiving data: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/history', methods=['GET'])
def get_history():
    """获取历史数据"""
    return jsonify({'history': history_data}), 200

@app.route('/stats', methods=['GET'])
def get_stats():
    """获取统计信息"""
    if not history_data:
        return jsonify({
            'total_communications': 0,
            'total_data': 0,
            'avg_latency': 0,
            'avg_throughput': 0,
            'active_qps': 0
        }), 200
    
    # 计算统计信息
    total_communications = len(history_data)
    total_data = sum(d.get('message_size', 0) for d in history_data)
    
    latencies = [d.get('latency_ms', 0) for d in history_data if 'latency_ms' in d]
    throughputs = [d.get('throughput_mbs', 0) for d in history_data if 'throughput_mbs' in d]
    
    avg_latency = sum(latencies) / len(latencies) if latencies else 0
    avg_throughput = sum(throughputs) / len(throughputs) if throughputs else 0
    
    # 统计活跃QP数量
    active_qps = len(set(d.get('qp_id') for d in history_data if 'qp_id' in d))
    
    return jsonify({
        'total_communications': total_communications,
        'total_data': total_data,
        'avg_latency': avg_latency,
        'avg_throughput': avg_throughput,
        'active_qps': active_qps
    }), 200

@socketio.on('connect')
def handle_connect():
    """处理客户端连接"""
    client_id = request.sid
    clients.append(client_id)
    print(f"Client connected: {client_id}")
    emit('connected', {'message': 'Connected to visualization server'})

@socketio.on('disconnect')
def handle_disconnect():
    """处理客户端断开连接"""
    client_id = request.sid
    if client_id in clients:
        clients.remove(client_id)
        print(f"Client disconnected: {client_id}")

@socketio.on('request_history')
def handle_request_history():
    """处理客户端请求历史数据"""
    emit('history', {'history': history_data})

@app.route('/')
def index():
    """提供可视化页面"""
    html_file = os.path.join(os.path.dirname(__file__), 'multi_qp_gpu_direct_visualization.html')
    return send_file(html_file)

def cleanup_old_data():
    """定期清理旧数据，保持历史数据在合理范围内"""
    global history_data
    max_history_size = 1000  # 最多保留1000条记录
    
    while True:
        time.sleep(300)  # 每5分钟清理一次
        if len(history_data) > max_history_size:
            history_data = history_data[-max_history_size:]
            print(f"Cleaned history data, now has {len(history_data)} records")

def main():
    """启动服务器"""
    print("Starting RDMA visualization server...")
    
    # 启动清理线程
    cleanup_thread = threading.Thread(target=cleanup_old_data, daemon=True)
    cleanup_thread.start()
    
    # 启动Flask应用
    socketio.run(app, host='0.0.0.0', port=5001, debug=False)

if __name__ == '__main__':
    main()