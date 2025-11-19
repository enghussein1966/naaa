#!/usr/bin/env python3
"""
System Status Checker for Multimodal Comparator
Check all running services and their health status
"""

import requests
import json
import time
from datetime import datetime

def check_service(name, url, timeout=5):
    """Check if a service is running and healthy"""
    try:
        response = requests.get(url, timeout=timeout)
        if response.status_code == 200:
            return {
                'status': 'healthy',
                'response_time': response.elapsed.total_seconds(),
                'data': response.json() if 'application/json' in response.headers.get('content-type', '') else None
            }
        else:
            return {
                'status': 'unhealthy',
                'status_code': response.status_code,
                'response_time': response.elapsed.total_seconds()
            }
    except requests.exceptions.RequestException as e:
        return {
            'status': 'unreachable',
            'error': str(e)
        }

def main():
    """Check all system services"""
    print("🔍 MULTIMODAL COMPARATOR SYSTEM STATUS CHECK")
    print("=" * 60)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    services = [
        {
            'name': 'Main API Server',
            'url': 'http://localhost:5000/api/health',
            'description': 'Primary Flask API with ML models'
        },
        {
            'name': 'Monitoring Dashboard',
            'url': 'http://localhost:9090/health',
            'description': 'Prometheus metrics collection'
        },
        {
            'name': 'Prometheus Metrics',
            'url': 'http://localhost:9090/metrics',
            'description': 'Metrics endpoint for monitoring'
        }
    ]
    
    results = {}
    
    for service in services:
        print(f"🔍 Checking {service['name']}...")
        result = check_service(service['name'], service['url'])
        results[service['name']] = result
        
        if result['status'] == 'healthy':
            print(f"✅ {service['name']}: HEALTHY")
            if 'response_time' in result:
                print(f"   Response time: {result['response_time']:.3f}s")
            if result.get('data'):
                print(f"   Data: {json.dumps(result['data'], indent=2)}")
        elif result['status'] == 'unhealthy':
            print(f"⚠️  {service['name']}: UNHEALTHY (HTTP {result.get('status_code', 'unknown')})")
        else:
            print(f"❌ {service['name']}: UNREACHABLE")
            if 'error' in result:
                print(f"   Error: {result['error']}")
        
        print(f"   Description: {service['description']}")
        print()
    
    # Summary
    healthy_count = sum(1 for r in results.values() if r['status'] == 'healthy')
    total_count = len(results)
    
    print("📊 SYSTEM SUMMARY")
    print("-" * 30)
    print(f"Total services: {total_count}")
    print(f"Healthy services: {healthy_count}")
    print(f"Health percentage: {(healthy_count/total_count)*100:.1f}%")
    
    if healthy_count == total_count:
        print("🎉 ALL SYSTEMS OPERATIONAL!")
    elif healthy_count > 0:
        print("⚠️  PARTIAL SYSTEM AVAILABILITY")
    else:
        print("❌ SYSTEM DOWN")
    
    print()
    print("🌐 AVAILABLE INTERFACES:")
    print("   • Main API: http://localhost:5000")
    print("   • API Health: http://localhost:5000/api/health")
    print("   • Monitoring: http://localhost:9090")
    print("   • Metrics: http://localhost:9090/metrics")
    print()
    
    return results

if __name__ == '__main__':
    main()