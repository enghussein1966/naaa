"""
FastAPI Middleware for Prometheus Metrics Integration
"""

import time
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from monitoring.prometheus_config import metrics_collector
import logging

logger = logging.getLogger(__name__)

class PrometheusMiddleware(BaseHTTPMiddleware):
    """Middleware to collect Prometheus metrics for API requests"""
    
    def __init__(self, app):
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next):
        # Record start time
        start_time = time.time()
        
        # Get request details
        method = request.method
        path = request.url.path
        
        # Call the next middleware/endpoint
        response = await call_next(request)
        
        # Calculate duration
        duration = time.time() - start_time
        
        # Record metrics
        try:
            metrics_collector.record_api_request(
                method=method,
                endpoint=path,
                status=response.status_code,
                duration=duration
            )
        except Exception as e:
            logger.error(f"Error recording API metrics: {e}")
        
        return response

# Metrics endpoint for Prometheus scraping
async def metrics_endpoint():
    """Endpoint that returns Prometheus metrics"""
    from monitoring.prometheus_config import get_metrics
    
    try:
        metrics_data = get_metrics()
        return Response(
            content=metrics_data,
            media_type="text/plain; version=0.0.4; charset=utf-8"
        )
    except Exception as e:
        logger.error(f"Error generating metrics: {e}")
        return Response(
            content="Error generating metrics",
            status_code=500
        )