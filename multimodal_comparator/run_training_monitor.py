#!/usr/bin/env python3
"""
Training Monitor Web Interface
Provides real-time monitoring of training progress
"""

import os
import json
import asyncio
import threading
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List

from flask import Flask, render_template_string, jsonify, request
from flask_socketio import SocketIO, emit
import psutil

# Training monitor template
MONITOR_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Multimodal Training Monitor</title>
    <script src="https://cdn.socket.io/4.0.0/socket.io.min.js"></script>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; }
        .header { background: #2c3e50; color: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; }
        .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin-bottom: 20px; }
        .stat-card { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .stat-title { font-size: 14px; color: #666; margin-bottom: 5px; }
        .stat-value { font-size: 24px; font-weight: bold; color: #2c3e50; }
        .chart-container { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 20px; }
        .log-container { background: #1e1e1e; color: #00ff00; padding: 20px; border-radius: 8px; max-height: 400px; overflow-y: auto; font-family: monospace; }
        .status-running { color: #27ae60; }
        .status-completed { color: #3498db; }
        .status-failed { color: #e74c3c; }
        .refresh-btn { background: #3498db; color: white; border: none; padding: 10px 20px; border-radius: 4px; cursor: pointer; }
        .refresh-btn:hover { background: #2980b9; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 Multimodal Training Monitor</h1>
            <p>Real-time monitoring of training progress and system metrics</p>
            <button class="refresh-btn" onclick="refreshData()">Refresh Data</button>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-title">Active Training Jobs</div>
                <div class="stat-value" id="active-jobs">0</div>
            </div>
            <div class="stat-card">
                <div class="stat-title">Completed Jobs</div>
                <div class="stat-value" id="completed-jobs">0</div>
            </div>
            <div class="stat-card">
                <div class="stat-title">GPU Utilization</div>
                <div class="stat-value" id="gpu-util">N/A</div>
            </div>
            <div class="stat-card">
                <div class="stat-title">Memory Usage</div>
                <div class="stat-value" id="memory-usage">0%</div>
            </div>
        </div>
        
        <div class="chart-container">
            <h3>Training Progress</h3>
            <div id="training-chart" style="height: 400px;"></div>
        </div>
        
        <div class="chart-container">
            <h3>System Resources</h3>
            <div id="system-chart" style="height: 300px;"></div>
        </div>
        
        <div class="chart-container">
            <h3>Training Jobs</h3>
            <table id="jobs-table" style="width: 100%; border-collapse: collapse;">
                <thead>
                    <tr style="background: #f8f9fa;">
                        <th style="padding: 10px; border: 1px solid #ddd;">Job ID</th>
                        <th style="padding: 10px; border: 1px solid #ddd;">Type</th>
                        <th style="padding: 10px; border: 1px solid #ddd;">Status</th>
                        <th style="padding: 10px; border: 1px solid #ddd;">Progress</th>
                        <th style="padding: 10px; border: 1px solid #ddd;">Started</th>
                    </tr>
                </thead>
                <tbody id="jobs-tbody">
                </tbody>
            </table>
        </div>
        
        <div class="chart-container">
            <h3>Training Logs</h3>
            <div class="log-container" id="training-logs">
                Connecting to training logs...
            </div>
        </div>
    </div>

    <script>
        const socket = io();
        
        // Initialize charts
        let trainingChart, systemChart;
        
        // Training progress chart
        Plotly.newPlot('training-chart', [
            {
                x: [],
                y: [],
                type: 'scatter',
                mode: 'lines+markers',
                name: 'Training Loss',
                line: {color: '#e74c3c'}
            },
            {
                x: [],
                y: [],
                type: 'scatter',
                mode: 'lines+markers',
                name: 'Validation Accuracy',
                yaxis: 'y2',
                line: {color: '#27ae60'}
            }
        ], {
            title: 'Training Metrics Over Time',
            xaxis: {title: 'Epoch'},
            yaxis: {title: 'Loss', side: 'left'},
            yaxis2: {title: 'Accuracy', side: 'right', overlaying: 'y'}
        });
        
        // System resources chart
        Plotly.newPlot('system-chart', [
            {
                x: [],
                y: [],
                type: 'scatter',
                mode: 'lines',
                name: 'CPU %',
                line: {color: '#3498db'}
            },
            {
                x: [],
                y: [],
                type: 'scatter',
                mode: 'lines',
                name: 'Memory %',
                line: {color: '#9b59b6'}
            },
            {
                x: [],
                y: [],
                type: 'scatter',
                mode: 'lines',
                name: 'GPU %',
                line: {color: '#f39c12'}
            }
        ], {
            title: 'System Resource Usage',
            xaxis: {title: 'Time'},
            yaxis: {title: 'Usage %', range: [0, 100]}
        });
        
        // Socket event handlers
        socket.on('training_update', function(data) {
            updateTrainingChart(data);
            updateStats(data);
        });
        
        socket.on('system_update', function(data) {
            updateSystemChart(data);
            updateSystemStats(data);
        });
        
        socket.on('jobs_update', function(data) {
            updateJobsTable(data);
        });
        
        socket.on('log_update', function(data) {
            updateLogs(data);
        });
        
        function updateTrainingChart(data) {
            if (data.epoch && data.loss) {
                Plotly.extendTraces('training-chart', {
                    x: [[data.epoch], [data.epoch]],
                    y: [[data.loss], [data.accuracy || 0]]
                }, [0, 1]);
            }
        }
        
        function updateSystemChart(data) {
            const now = new Date();
            Plotly.extendTraces('system-chart', {
                x: [[now], [now], [now]],
                y: [[data.cpu_percent], [data.memory_percent], [data.gpu_percent || 0]]
            }, [0, 1, 2]);
        }
        
        function updateStats(data) {
            document.getElementById('active-jobs').textContent = data.active_jobs || 0;
            document.getElementById('completed-jobs').textContent = data.completed_jobs || 0;
        }
        
        function updateSystemStats(data) {
            document.getElementById('gpu-util').textContent = data.gpu_percent ? data.gpu_percent + '%' : 'N/A';
            document.getElementById('memory-usage').textContent = data.memory_percent + '%';
        }
        
        function updateJobsTable(jobs) {
            const tbody = document.getElementById('jobs-tbody');
            tbody.innerHTML = '';
            
            jobs.forEach(job => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td style="padding: 10px; border: 1px solid #ddd;">${job.id}</td>
                    <td style="padding: 10px; border: 1px solid #ddd;">${job.type}</td>
                    <td style="padding: 10px; border: 1px solid #ddd;" class="status-${job.status}">${job.status}</td>
                    <td style="padding: 10px; border: 1px solid #ddd;">${job.progress}%</td>
                    <td style="padding: 10px; border: 1px solid #ddd;">${job.started}</td>
                `;
                tbody.appendChild(row);
            });
        }
        
        function updateLogs(logs) {
            const container = document.getElementById('training-logs');
            container.innerHTML = logs.join('<br>');
            container.scrollTop = container.scrollHeight;
        }
        
        function refreshData() {
            socket.emit('request_update');
        }
        
        // Auto-refresh every 5 seconds
        setInterval(refreshData, 5000);
        
        // Initial data request
        refreshData();
    </script>
</body>
</html>
"""

class TrainingMonitor:
    """Training monitor with web interface"""
    
    def __init__(self, port=8080):
        self.port = port
        self.app = Flask(__name__)
        self.socketio = SocketIO(self.app, cors_allowed_origins="*")
        
        # Data storage
        self.training_data = []
        self.system_data = []
        self.jobs_data = []
        self.logs = []
        
        # Setup routes
        self._setup_routes()
        self._setup_socketio()
        
        # Start background tasks
        self._start_background_tasks()
    
    def _setup_routes(self):
        """Setup Flask routes"""
        
        @self.app.route('/')
        def index():
            return render_template_string(MONITOR_TEMPLATE)
        
        @self.app.route('/api/status')
        def get_status():
            return jsonify({
                'active_jobs': len([j for j in self.jobs_data if j['status'] == 'running']),
                'completed_jobs': len([j for j in self.jobs_data if j['status'] == 'completed']),
                'total_jobs': len(self.jobs_data),
                'system_info': self._get_system_info()
            })
        
        @self.app.route('/api/jobs')
        def get_jobs():
            return jsonify(self.jobs_data)
        
        @self.app.route('/api/logs')
        def get_logs():
            return jsonify(self.logs[-100:])  # Last 100 log entries
    
    def _setup_socketio(self):
        """Setup SocketIO events"""
        
        @self.socketio.on('request_update')
        def handle_update_request():
            # Send current data
            self.socketio.emit('jobs_update', self.jobs_data)
            self.socketio.emit('log_update', self.logs[-50:])
            
            # Send latest training data
            if self.training_data:
                self.socketio.emit('training_update', self.training_data[-1])
            
            # Send latest system data
            if self.system_data:
                self.socketio.emit('system_update', self.system_data[-1])
    
    def _start_background_tasks(self):
        """Start background monitoring tasks"""
        
        def system_monitor():
            while True:
                try:
                    system_info = self._get_system_info()
                    self.system_data.append(system_info)
                    
                    # Keep only last 100 data points
                    if len(self.system_data) > 100:
                        self.system_data = self.system_data[-100:]
                    
                    # Emit to connected clients
                    self.socketio.emit('system_update', system_info)
                    
                except Exception as e:
                    print(f"System monitor error: {e}")
                
                threading.Event().wait(2)  # Update every 2 seconds
        
        def training_monitor():
            while True:
                try:
                    # Check for new training logs
                    self._check_training_logs()
                    
                    # Check for job updates
                    self._check_job_updates()
                    
                except Exception as e:
                    print(f"Training monitor error: {e}")
                
                threading.Event().wait(5)  # Update every 5 seconds
        
        # Start monitoring threads
        threading.Thread(target=system_monitor, daemon=True).start()
        threading.Thread(target=training_monitor, daemon=True).start()
    
    def _get_system_info(self) -> Dict[str, Any]:
        """Get current system information"""
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        
        # Try to get GPU info
        gpu_percent = None
        try:
            import pynvml
            pynvml.nvmlInit()
            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            utilization = pynvml.nvmlDeviceGetUtilizationRates(handle)
            gpu_percent = utilization.gpu
        except:
            pass
        
        return {
            'timestamp': datetime.now().isoformat(),
            'cpu_percent': cpu_percent,
            'memory_percent': memory.percent,
            'memory_used_gb': memory.used / (1024**3),
            'memory_total_gb': memory.total / (1024**3),
            'gpu_percent': gpu_percent,
            'disk_usage': psutil.disk_usage('/').percent if os.name != 'nt' else psutil.disk_usage('C:').percent
        }
    
    def _check_training_logs(self):
        """Check for new training logs"""
        logs_dir = Path('logs/training')
        if logs_dir.exists():
            for log_file in logs_dir.glob('*.log'):
                try:
                    with open(log_file, 'r') as f:
                        lines = f.readlines()
                        new_lines = lines[-10:]  # Get last 10 lines
                        
                        for line in new_lines:
                            if line.strip() and line not in self.logs:
                                self.logs.append(line.strip())
                                
                                # Parse training metrics from logs
                                if 'epoch' in line.lower() and 'loss' in line.lower():
                                    self._parse_training_metrics(line)
                        
                        # Keep only last 1000 log entries
                        if len(self.logs) > 1000:
                            self.logs = self.logs[-1000:]
                        
                        # Emit new logs
                        self.socketio.emit('log_update', self.logs[-50:])
                        
                except Exception as e:
                    print(f"Error reading log file {log_file}: {e}")
    
    def _parse_training_metrics(self, log_line: str):
        """Parse training metrics from log line"""
        try:
            # Simple parsing - in practice, you'd use more sophisticated parsing
            if 'Epoch' in log_line and 'Loss' in log_line:
                import re
                epoch_match = re.search(r'Epoch[:\s]+(\d+)', log_line)
                loss_match = re.search(r'Loss[:\s]+([\d.]+)', log_line)
                acc_match = re.search(r'Acc[uracy]*[:\s]+([\d.]+)', log_line)
                
                if epoch_match and loss_match:
                    training_point = {
                        'timestamp': datetime.now().isoformat(),
                        'epoch': int(epoch_match.group(1)),
                        'loss': float(loss_match.group(1)),
                        'accuracy': float(acc_match.group(1)) if acc_match else None
                    }
                    
                    self.training_data.append(training_point)
                    
                    # Keep only last 1000 data points
                    if len(self.training_data) > 1000:
                        self.training_data = self.training_data[-1000:]
                    
                    # Emit training update
                    self.socketio.emit('training_update', training_point)
                    
        except Exception as e:
            print(f"Error parsing training metrics: {e}")
    
    def _check_job_updates(self):
        """Check for job status updates"""
        # In practice, this would query the database for training jobs
        # For now, we'll create mock data
        
        # Check if we need to add mock jobs
        if len(self.jobs_data) == 0:
            self.jobs_data = [
                {
                    'id': 'img_001',
                    'type': 'Image Classification',
                    'status': 'running',
                    'progress': 75,
                    'started': '2024-09-13 14:30:00'
                },
                {
                    'id': 'txt_001',
                    'type': 'Text Embedding',
                    'status': 'completed',
                    'progress': 100,
                    'started': '2024-09-13 13:15:00'
                }
            ]
        
        # Emit jobs update
        self.socketio.emit('jobs_update', self.jobs_data)
    
    def run(self):
        """Run the training monitor"""
        print(f"🖥️  Training Monitor starting on http://localhost:{self.port}")
        print("📊 Real-time training monitoring and system metrics")
        print("=" * 60)
        
        self.socketio.run(
            self.app,
            host='0.0.0.0',
            port=self.port,
            debug=False,
            allow_unsafe_werkzeug=True
        )

def start_training_monitor(port=8080):
    """Start training monitor"""
    monitor = TrainingMonitor(port)
    monitor.run()

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Training Monitor')
    parser.add_argument('--port', type=int, default=8080, help='Port to run monitor on')
    args = parser.parse_args()
    
    start_training_monitor(args.port)