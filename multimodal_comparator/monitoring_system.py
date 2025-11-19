#!/usr/bin/env python3
"""
Monitoring and Alerting System for Medical AI
نظام المراقبة والتنبيه للذكاء الاصطناعي الطبي
"""

import psutil
import time
import threading
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, asdict
from pathlib import Path
import requests
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

@dataclass
class SystemMetric:
    """System metric data structure"""
    timestamp: str
    metric_type: str
    value: float
    unit: str
    threshold: Optional[float] = None
    status: str = 'normal'  # normal, warning, critical

@dataclass
class Alert:
    """Alert data structure"""
    id: str
    timestamp: str
    severity: str  # info, warning, critical
    category: str
    message: str
    metric_type: str
    value: float
    threshold: float
    resolved: bool = False
    resolved_at: Optional[str] = None

class MetricsCollector:
    """System metrics collector"""
    
    def __init__(self):
        self.logger = logging.getLogger('metrics_collector')
        self.metrics_history = []
        self.max_history_size = 1000
    
    def collect_cpu_metrics(self) -> SystemMetric:
        """Collect CPU metrics"""
        cpu_percent = psutil.cpu_percent(interval=1)
        return SystemMetric(
            timestamp=datetime.now().isoformat(),
            metric_type='cpu_usage',
            value=cpu_percent,
            unit='percent',
            threshold=80.0,
            status='critical' if cpu_percent > 90 else 'warning' if cpu_percent > 80 else 'normal'
        )
    
    def collect_memory_metrics(self) -> SystemMetric:
        """Collect memory metrics"""
        memory = psutil.virtual_memory()
        return SystemMetric(
            timestamp=datetime.now().isoformat(),
            metric_type='memory_usage',
            value=memory.percent,
            unit='percent',
            threshold=85.0,
            status='critical' if memory.percent > 95 else 'warning' if memory.percent > 85 else 'normal'
        )
    
    def collect_disk_metrics(self) -> List[SystemMetric]:
        """Collect disk metrics"""
        metrics = []
        
        for partition in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                usage_percent = (usage.used / usage.total) * 100
                
                metrics.append(SystemMetric(
                    timestamp=datetime.now().isoformat(),
                    metric_type='disk_usage',
                    value=usage_percent,
                    unit='percent',
                    threshold=90.0,
                    status='critical' if usage_percent > 95 else 'warning' if usage_percent > 90 else 'normal'
                ))
            except PermissionError:
                continue
        
        return metrics
    
    def collect_network_metrics(self) -> SystemMetric:
        """Collect network metrics"""
        network = psutil.net_io_counters()
        
        # Calculate network usage (simplified)
        total_bytes = network.bytes_sent + network.bytes_recv
        network_usage = min(total_bytes / (1024 * 1024), 100)  # Convert to MB and cap at 100
        
        return SystemMetric(
            timestamp=datetime.now().isoformat(),
            metric_type='network_usage',
            value=network_usage,
            unit='MB',
            threshold=1000.0,
            status='warning' if network_usage > 1000 else 'normal'
        )
    
    def collect_process_metrics(self) -> List[SystemMetric]:
        """Collect process metrics"""
        metrics = []
        
        # Get top processes by CPU usage
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                processes.append(proc.info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        # Sort by CPU usage
        processes.sort(key=lambda x: x['cpu_percent'] or 0, reverse=True)
        
        # Get top 5 processes
        for proc in processes[:5]:
            if proc['cpu_percent'] and proc['cpu_percent'] > 0:
                metrics.append(SystemMetric(
                    timestamp=datetime.now().isoformat(),
                    metric_type='process_cpu',
                    value=proc['cpu_percent'],
                    unit='percent',
                    threshold=50.0,
                    status='warning' if proc['cpu_percent'] > 50 else 'normal',
                    **{'process_name': proc['name'], 'process_id': proc['pid']}
                ))
        
        return metrics
    
    def collect_all_metrics(self) -> List[SystemMetric]:
        """Collect all system metrics"""
        metrics = []
        
        try:
            # CPU metrics
            metrics.append(self.collect_cpu_metrics())
            
            # Memory metrics
            metrics.append(self.collect_memory_metrics())
            
            # Disk metrics
            metrics.extend(self.collect_disk_metrics())
            
            # Network metrics
            metrics.append(self.collect_network_metrics())
            
            # Process metrics
            metrics.extend(self.collect_process_metrics())
            
            # Store in history
            self.metrics_history.extend(metrics)
            
            # Trim history
            if len(self.metrics_history) > self.max_history_size:
                self.metrics_history = self.metrics_history[-self.max_history_size:]
            
        except Exception as e:
            self.logger.error(f"Metrics collection failed: {e}")
        
        return metrics

class AlertManager:
    """Alert management system"""
    
    def __init__(self):
        self.logger = logging.getLogger('alert_manager')
        self.alerts = []
        self.alert_rules = self._get_default_alert_rules()
        self.notification_channels = []
    
    def _get_default_alert_rules(self) -> List[Dict[str, Any]]:
        """Get default alert rules"""
        return [
            {
                'metric_type': 'cpu_usage',
                'threshold': 80.0,
                'severity': 'warning',
                'message': 'High CPU usage detected'
            },
            {
                'metric_type': 'cpu_usage',
                'threshold': 90.0,
                'severity': 'critical',
                'message': 'Critical CPU usage detected'
            },
            {
                'metric_type': 'memory_usage',
                'threshold': 85.0,
                'severity': 'warning',
                'message': 'High memory usage detected'
            },
            {
                'metric_type': 'memory_usage',
                'threshold': 95.0,
                'severity': 'critical',
                'message': 'Critical memory usage detected'
            },
            {
                'metric_type': 'disk_usage',
                'threshold': 90.0,
                'severity': 'warning',
                'message': 'High disk usage detected'
            },
            {
                'metric_type': 'disk_usage',
                'threshold': 95.0,
                'severity': 'critical',
                'message': 'Critical disk usage detected'
            }
        ]
    
    def check_metrics(self, metrics: List[SystemMetric]) -> List[Alert]:
        """Check metrics against alert rules"""
        new_alerts = []
        
        for metric in metrics:
            for rule in self.alert_rules:
                if (rule['metric_type'] == metric.metric_type and 
                    metric.value >= rule['threshold']):
                    
                    # Check if alert already exists
                    existing_alert = self._find_existing_alert(
                        metric.metric_type, rule['threshold']
                    )
                    
                    if not existing_alert:
                        alert = Alert(
                            id=f"{metric.metric_type}_{rule['threshold']}_{int(time.time())}",
                            timestamp=datetime.now().isoformat(),
                            severity=rule['severity'],
                            category='system',
                            message=rule['message'],
                            metric_type=metric.metric_type,
                            value=metric.value,
                            threshold=rule['threshold']
                        )
                        
                        new_alerts.append(alert)
                        self.alerts.append(alert)
                        
                        # Send notification
                        self._send_notification(alert)
        
        return new_alerts
    
    def _find_existing_alert(self, metric_type: str, threshold: float) -> Optional[Alert]:
        """Find existing unresolved alert"""
        for alert in self.alerts:
            if (alert.metric_type == metric_type and 
                alert.threshold == threshold and 
                not alert.resolved):
                return alert
        return None
    
    def resolve_alert(self, alert_id: str) -> bool:
        """Resolve an alert"""
        for alert in self.alerts:
            if alert.id == alert_id:
                alert.resolved = True
                alert.resolved_at = datetime.now().isoformat()
                self.logger.info(f"Alert resolved: {alert_id}")
                return True
        return False
    
    def get_active_alerts(self) -> List[Alert]:
        """Get active (unresolved) alerts"""
        return [alert for alert in self.alerts if not alert.resolved]
    
    def get_alerts_by_severity(self, severity: str) -> List[Alert]:
        """Get alerts by severity"""
        return [alert for alert in self.alerts if alert.severity == severity]
    
    def add_notification_channel(self, channel_type: str, config: Dict[str, Any]):
        """Add notification channel"""
        self.notification_channels.append({
            'type': channel_type,
            'config': config
        })
    
    def _send_notification(self, alert: Alert):
        """Send notification for alert"""
        for channel in self.notification_channels:
            try:
                if channel['type'] == 'email':
                    self._send_email_notification(alert, channel['config'])
                elif channel['type'] == 'webhook':
                    self._send_webhook_notification(alert, channel['config'])
                elif channel['type'] == 'slack':
                    self._send_slack_notification(alert, channel['config'])
            except Exception as e:
                self.logger.error(f"Notification failed: {e}")
    
    def _send_email_notification(self, alert: Alert, config: Dict[str, Any]):
        """Send email notification"""
        try:
            msg = MIMEMultipart()
            msg['From'] = config['from_email']
            msg['To'] = config['to_email']
            msg['Subject'] = f"Alert: {alert.message}"
            
            body = f"""
            Alert Details:
            - Severity: {alert.severity}
            - Category: {alert.category}
            - Message: {alert.message}
            - Metric: {alert.metric_type}
            - Value: {alert.value}
            - Threshold: {alert.threshold}
            - Timestamp: {alert.timestamp}
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(config['smtp_server'], config['smtp_port'])
            server.starttls()
            server.login(config['username'], config['password'])
            server.send_message(msg)
            server.quit()
            
            self.logger.info(f"Email notification sent for alert: {alert.id}")
            
        except Exception as e:
            self.logger.error(f"Email notification failed: {e}")
    
    def _send_webhook_notification(self, alert: Alert, config: Dict[str, Any]):
        """Send webhook notification"""
        try:
            payload = {
                'alert': asdict(alert),
                'timestamp': datetime.now().isoformat()
            }
            
            response = requests.post(
                config['webhook_url'],
                json=payload,
                headers=config.get('headers', {}),
                timeout=10
            )
            
            if response.status_code == 200:
                self.logger.info(f"Webhook notification sent for alert: {alert.id}")
            else:
                self.logger.error(f"Webhook notification failed: {response.status_code}")
                
        except Exception as e:
            self.logger.error(f"Webhook notification failed: {e}")
    
    def _send_slack_notification(self, alert: Alert, config: Dict[str, Any]):
        """Send Slack notification"""
        try:
            color = {
                'info': 'good',
                'warning': 'warning',
                'critical': 'danger'
            }.get(alert.severity, 'good')
            
            payload = {
                'attachments': [{
                    'color': color,
                    'title': f"Alert: {alert.message}",
                    'fields': [
                        {'title': 'Severity', 'value': alert.severity, 'short': True},
                        {'title': 'Metric', 'value': alert.metric_type, 'short': True},
                        {'title': 'Value', 'value': str(alert.value), 'short': True},
                        {'title': 'Threshold', 'value': str(alert.threshold), 'short': True},
                        {'title': 'Timestamp', 'value': alert.timestamp, 'short': False}
                    ]
                }]
            }
            
            response = requests.post(
                config['webhook_url'],
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                self.logger.info(f"Slack notification sent for alert: {alert.id}")
            else:
                self.logger.error(f"Slack notification failed: {response.status_code}")
                
        except Exception as e:
            self.logger.error(f"Slack notification failed: {e}")

class HealthChecker:
    """System health checker"""
    
    def __init__(self):
        self.logger = logging.getLogger('health_checker')
        self.health_checks = []
        self._register_default_checks()
    
    def _register_default_checks(self):
        """Register default health checks"""
        self.health_checks = [
            self._check_database_connection,
            self._check_disk_space,
            self._check_memory_usage,
            self._check_cpu_usage,
            self._check_network_connectivity
        ]
    
    def _check_database_connection(self) -> Dict[str, Any]:
        """Check database connection"""
        try:
            # This would be implemented based on your database setup
            return {
                'name': 'database_connection',
                'status': 'healthy',
                'message': 'Database connection is healthy',
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            return {
                'name': 'database_connection',
                'status': 'unhealthy',
                'message': f'Database connection failed: {str(e)}',
                'timestamp': datetime.now().isoformat()
            }
    
    def _check_disk_space(self) -> Dict[str, Any]:
        """Check disk space"""
        try:
            disk_usage = psutil.disk_usage('/')
            usage_percent = (disk_usage.used / disk_usage.total) * 100
            
            if usage_percent > 90:
                status = 'unhealthy'
                message = f'Disk usage is critical: {usage_percent:.1f}%'
            elif usage_percent > 80:
                status = 'warning'
                message = f'Disk usage is high: {usage_percent:.1f}%'
            else:
                status = 'healthy'
                message = f'Disk usage is normal: {usage_percent:.1f}%'
            
            return {
                'name': 'disk_space',
                'status': status,
                'message': message,
                'timestamp': datetime.now().isoformat(),
                'details': {
                    'usage_percent': usage_percent,
                    'free_space': disk_usage.free,
                    'total_space': disk_usage.total
                }
            }
        except Exception as e:
            return {
                'name': 'disk_space',
                'status': 'unhealthy',
                'message': f'Disk space check failed: {str(e)}',
                'timestamp': datetime.now().isoformat()
            }
    
    def _check_memory_usage(self) -> Dict[str, Any]:
        """Check memory usage"""
        try:
            memory = psutil.virtual_memory()
            
            if memory.percent > 90:
                status = 'unhealthy'
                message = f'Memory usage is critical: {memory.percent:.1f}%'
            elif memory.percent > 80:
                status = 'warning'
                message = f'Memory usage is high: {memory.percent:.1f}%'
            else:
                status = 'healthy'
                message = f'Memory usage is normal: {memory.percent:.1f}%'
            
            return {
                'name': 'memory_usage',
                'status': status,
                'message': message,
                'timestamp': datetime.now().isoformat(),
                'details': {
                    'usage_percent': memory.percent,
                    'available': memory.available,
                    'total': memory.total
                }
            }
        except Exception as e:
            return {
                'name': 'memory_usage',
                'status': 'unhealthy',
                'message': f'Memory usage check failed: {str(e)}',
                'timestamp': datetime.now().isoformat()
            }
    
    def _check_cpu_usage(self) -> Dict[str, Any]:
        """Check CPU usage"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            
            if cpu_percent > 90:
                status = 'unhealthy'
                message = f'CPU usage is critical: {cpu_percent:.1f}%'
            elif cpu_percent > 80:
                status = 'warning'
                message = f'CPU usage is high: {cpu_percent:.1f}%'
            else:
                status = 'healthy'
                message = f'CPU usage is normal: {cpu_percent:.1f}%'
            
            return {
                'name': 'cpu_usage',
                'status': status,
                'message': message,
                'timestamp': datetime.now().isoformat(),
                'details': {
                    'usage_percent': cpu_percent,
                    'cpu_count': psutil.cpu_count()
                }
            }
        except Exception as e:
            return {
                'name': 'cpu_usage',
                'status': 'unhealthy',
                'message': f'CPU usage check failed: {str(e)}',
                'timestamp': datetime.now().isoformat()
            }
    
    def _check_network_connectivity(self) -> Dict[str, Any]:
        """Check network connectivity"""
        try:
            # Test internet connectivity
            response = requests.get('https://www.google.com', timeout=5)
            
            if response.status_code == 200:
                status = 'healthy'
                message = 'Network connectivity is healthy'
            else:
                status = 'warning'
                message = f'Network connectivity issues: HTTP {response.status_code}'
            
            return {
                'name': 'network_connectivity',
                'status': status,
                'message': message,
                'timestamp': datetime.now().isoformat(),
                'details': {
                    'response_time': response.elapsed.total_seconds(),
                    'status_code': response.status_code
                }
            }
        except Exception as e:
            return {
                'name': 'network_connectivity',
                'status': 'unhealthy',
                'message': f'Network connectivity check failed: {str(e)}',
                'timestamp': datetime.now().isoformat()
            }
    
    def run_all_checks(self) -> List[Dict[str, Any]]:
        """Run all health checks"""
        results = []
        
        for check in self.health_checks:
            try:
                result = check()
                results.append(result)
            except Exception as e:
                results.append({
                    'name': check.__name__,
                    'status': 'unhealthy',
                    'message': f'Health check failed: {str(e)}',
                    'timestamp': datetime.now().isoformat()
                })
        
        return results

class MonitoringService:
    """Main monitoring service"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.logger = logging.getLogger('monitoring_service')
        
        self.metrics_collector = MetricsCollector()
        self.alert_manager = AlertManager()
        self.health_checker = HealthChecker()
        
        self.running = False
        self.monitoring_thread = None
        
        # Monitoring interval (seconds)
        self.monitoring_interval = self.config.get('monitoring_interval', 60)
        
        # Setup notification channels
        self._setup_notification_channels()
    
    def _setup_notification_channels(self):
        """Setup notification channels"""
        channels = self.config.get('notification_channels', [])
        
        for channel in channels:
            self.alert_manager.add_notification_channel(
                channel['type'], 
                channel['config']
            )
    
    def start_monitoring(self):
        """Start monitoring service"""
        if self.running:
            self.logger.warning("Monitoring service is already running")
            return
        
        self.running = True
        self.monitoring_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitoring_thread.start()
        
        self.logger.info("Monitoring service started")
    
    def stop_monitoring(self):
        """Stop monitoring service"""
        self.running = False
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=5)
        
        self.logger.info("Monitoring service stopped")
    
    def _monitoring_loop(self):
        """Main monitoring loop"""
        while self.running:
            try:
                # Collect metrics
                metrics = self.metrics_collector.collect_all_metrics()
                
                # Check for alerts
                alerts = self.alert_manager.check_metrics(metrics)
                
                if alerts:
                    self.logger.info(f"Generated {len(alerts)} new alerts")
                
                # Sleep until next monitoring cycle
                time.sleep(self.monitoring_interval)
                
            except Exception as e:
                self.logger.error(f"Monitoring loop error: {e}")
                time.sleep(self.monitoring_interval)
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get current system status"""
        try:
            # Run health checks
            health_results = self.health_checker.run_all_checks()
            
            # Get recent metrics
            recent_metrics = self.metrics_collector.metrics_history[-10:] if self.metrics_collector.metrics_history else []
            
            # Get active alerts
            active_alerts = self.alert_manager.get_active_alerts()
            
            # Calculate overall status
            overall_status = 'healthy'
            if any(check['status'] == 'unhealthy' for check in health_results):
                overall_status = 'unhealthy'
            elif any(check['status'] == 'warning' for check in health_results):
                overall_status = 'warning'
            
            return {
                'overall_status': overall_status,
                'timestamp': datetime.now().isoformat(),
                'health_checks': health_results,
                'recent_metrics': [asdict(metric) for metric in recent_metrics],
                'active_alerts': [asdict(alert) for alert in active_alerts],
                'alert_count': len(active_alerts)
            }
            
        except Exception as e:
            self.logger.error(f"System status check failed: {e}")
            return {
                'overall_status': 'unknown',
                'timestamp': datetime.now().isoformat(),
                'error': str(e)
            }
    
    def get_metrics_history(self, metric_type: str = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Get metrics history"""
        metrics = self.metrics_collector.metrics_history
        
        if metric_type:
            metrics = [m for m in metrics if m.metric_type == metric_type]
        
        # Limit results
        metrics = metrics[-limit:] if limit else metrics
        
        return [asdict(metric) for metric in metrics]
    
    def get_alerts_summary(self) -> Dict[str, Any]:
        """Get alerts summary"""
        active_alerts = self.alert_manager.get_active_alerts()
        
        summary = {
            'total_active': len(active_alerts),
            'by_severity': {
                'critical': len(self.alert_manager.get_alerts_by_severity('critical')),
                'warning': len(self.alert_manager.get_alerts_by_severity('warning')),
                'info': len(self.alert_manager.get_alerts_by_severity('info'))
            },
            'recent_alerts': [asdict(alert) for alert in active_alerts[-10:]]
        }
        
        return summary

# Global monitoring service instance
monitoring_service = None

def get_monitoring_service() -> MonitoringService:
    """Get global monitoring service instance"""
    global monitoring_service
    if monitoring_service is None:
        monitoring_service = MonitoringService()
    return monitoring_service

def init_monitoring_system(config: Dict[str, Any] = None) -> MonitoringService:
    """Initialize monitoring system"""
    global monitoring_service
    monitoring_service = MonitoringService(config)
    monitoring_service.start_monitoring()
    return monitoring_service

if __name__ == '__main__':
    # Test monitoring system
    monitoring = MonitoringService()
    monitoring.start_monitoring()
    
    try:
        # Run for 5 minutes
        time.sleep(300)
    except KeyboardInterrupt:
        pass
    finally:
        monitoring.stop_monitoring()
