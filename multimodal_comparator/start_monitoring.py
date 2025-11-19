#!/usr/bin/env python3
"""
Start Monitoring Dashboard for Multimodal Comparator
Simple script to start Prometheus metrics collection and provide monitoring endpoints
"""

import time
import threading
from flask import Flask, jsonify, Response
from monitoring.prometheus_config import (
    start_metrics_collection, 
    get_metrics, 
    metrics_collector
)

# Create monitoring app
monitoring_app = Flask(__name__)

@monitoring_app.route('/metrics')
def prometheus_metrics():
    """Prometheus metrics endpoint"""
    return Response(get_metrics(), mimetype='text/plain')

@monitoring_app.route('/health')
def health():
    """Health check for monitoring service"""
    return jsonify({
        'status': 'healthy',
        'monitoring': 'active',
        'timestamp': time.time()
    })

@monitoring_app.route('/test')
def test_metrics():
    """Test metrics collection"""
    # Record some test metrics
    metrics_collector.record_api_request('GET', '/test', 200, 0.1)
    metrics_collector.record_file_upload('image', 'success', 1024000)
    metrics_collector.record_security_event('login', 'info')
    
    return jsonify({
        'message': 'Test metrics recorded',
        'status': 'success'
    })

def start_monitoring():
    """Start the monitoring system"""
    print("🔍 Starting Prometheus metrics collection...")
    start_metrics_collection()
    print("✅ Metrics collection started")
    
    print("🌐 Starting monitoring web server on port 9090...")
    monitoring_app.run(host='0.0.0.0', port=9090, debug=False)

if __name__ == '__main__':
    start_monitoring()