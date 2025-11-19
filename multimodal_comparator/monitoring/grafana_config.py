"""
Grafana Dashboard Configuration
JSON configuration for comprehensive system monitoring
"""

DASHBOARD_CONFIG = {
    "dashboard": {
        "id": None,
        "title": "Admin Training Dashboard - System Monitoring",
        "tags": ["training", "dashboard", "monitoring"],
        "timezone": "browser",
        "panels": [
            {
                "id": 1,
                "title": "System Overview",
                "type": "stat",
                "targets": [
                    {
                        "expr": "system_cpu_usage_percent",
                        "legendFormat": "CPU Usage"
                    },
                    {
                        "expr": "system_memory_usage_percent", 
                        "legendFormat": "Memory Usage"
                    },
                    {
                        "expr": "system_disk_usage_percent",
                        "legendFormat": "Disk Usage"
                    }
                ],
                "gridPos": {"h": 8, "w": 12, "x": 0, "y": 0}
            },
            {
                "id": 2,
                "title": "API Request Rate",
                "type": "graph",
                "targets": [
                    {
                        "expr": "rate(api_requests_total[5m])",
                        "legendFormat": "Requests/sec"
                    }
                ],
                "gridPos": {"h": 8, "w": 12, "x": 12, "y": 0}
            },
            {
                "id": 3,
                "title": "Training Jobs Status",
                "type": "piechart",
                "targets": [
                    {
                        "expr": "training_jobs_total",
                        "legendFormat": "{{status}}"
                    }
                ],
                "gridPos": {"h": 8, "w": 8, "x": 0, "y": 8}
            },
            {
                "id": 4,
                "title": "Active Users by Role",
                "type": "bargraph",
                "targets": [
                    {
                        "expr": "active_users_total",
                        "legendFormat": "{{role}} - {{subscription}}"
                    }
                ],
                "gridPos": {"h": 8, "w": 8, "x": 8, "y": 8}
            },
            {
                "id": 5,
                "title": "File Upload Volume",
                "type": "graph",
                "targets": [
                    {
                        "expr": "rate(file_uploads_total[1h])",
                        "legendFormat": "{{media_type}}"
                    }
                ],
                "gridPos": {"h": 8, "w": 8, "x": 16, "y": 8}
            },
            {
                "id": 6,
                "title": "Security Events",
                "type": "table",
                "targets": [
                    {
                        "expr": "security_events_total",
                        "legendFormat": "{{event_type}} - {{severity}}"
                    }
                ],
                "gridPos": {"h": 8, "w": 12, "x": 0, "y": 16}
            },
            {
                "id": 7,
                "title": "Celery Queue Size",
                "type": "stat",
                "targets": [
                    {
                        "expr": "celery_queue_size",
                        "legendFormat": "{{queue_name}}"
                    }
                ],
                "gridPos": {"h": 8, "w": 12, "x": 12, "y": 16}
            }
        ],
        "time": {
            "from": "now-1h",
            "to": "now"
        },
        "refresh": "30s"
    }
}

ALERTING_RULES = [
    {
        "alert": "HighCPUUsage",
        "expr": "system_cpu_usage_percent > 80",
        "for": "5m",
        "labels": {"severity": "warning"},
        "annotations": {
            "summary": "High CPU usage detected",
            "description": "CPU usage has been above 80% for more than 5 minutes"
        }
    },
    {
        "alert": "HighMemoryUsage", 
        "expr": "system_memory_usage_percent > 85",
        "for": "3m",
        "labels": {"severity": "warning"},
        "annotations": {
            "summary": "High memory usage detected",
            "description": "Memory usage has been above 85% for more than 3 minutes"
        }
    },
    {
        "alert": "TrainingJobsFailed",
        "expr": "increase(training_jobs_total{status=\"FAILED\"}[1h]) > 5",
        "for": "1m",
        "labels": {"severity": "critical"},
        "annotations": {
            "summary": "Multiple training jobs failing",
            "description": "More than 5 training jobs have failed in the last hour"
        }
    },
    {
        "alert": "HighFailedLoginRate",
        "expr": "increase(failed_login_attempts_total[5m]) > 10",
        "for": "1m", 
        "labels": {"severity": "warning"},
        "annotations": {
            "summary": "High failed login rate",
            "description": "More than 10 failed login attempts in the last 5 minutes"
        }
    },
    {
        "alert": "CeleryQueueBacklog",
        "expr": "celery_queue_size > 100",
        "for": "2m",
        "labels": {"severity": "warning"},
        "annotations": {
            "summary": "Celery queue backlog",
            "description": "Celery queue has more than 100 pending tasks"
        }
    }
]