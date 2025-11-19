"""
Swagger UI and Redoc Integration for All APIs
تكامل Swagger UI وRedoc لجميع APIs
"""

from flask import Flask, Blueprint, render_template, jsonify
from flask_cors import CORS
import json
import os
from pathlib import Path

# Swagger UI and Redoc templates
SWAGGER_UI_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Medical AI System - API Documentation</title>
    <link rel="stylesheet" type="text/css" href="https://unpkg.com/swagger-ui-dist@5.9.0/swagger-ui.css" />
    <style>
        html { box-sizing: border-box; overflow: -moz-scrollbars-vertical; overflow-y: scroll; }
        *, *:before, *:after { box-sizing: inherit; }
        body { margin:0; background: #fafafa; }
        .swagger-ui .topbar { display: none; }
        .swagger-ui .info .title { color: #2c3e50; }
        .swagger-ui .info .description { color: #34495e; }
    </style>
</head>
<body>
    <div id="swagger-ui"></div>
    <script src="https://unpkg.com/swagger-ui-dist@5.9.0/swagger-ui-bundle.js"></script>
    <script src="https://unpkg.com/swagger-ui-dist@5.9.0/swagger-ui-standalone-preset.js"></script>
    <script>
        window.onload = function() {
            const ui = SwaggerUIBundle({
                url: '/api/swagger.json',
                dom_id: '#swagger-ui',
                deepLinking: true,
                presets: [
                    SwaggerUIBundle.presets.apis,
                    SwaggerUIStandalonePreset
                ],
                plugins: [
                    SwaggerUIBundle.plugins.DownloadUrl
                ],
                layout: "StandaloneLayout",
                validatorUrl: null,
                docExpansion: "list",
                filter: true,
                showExtensions: true,
                showCommonExtensions: true
            });
        };
    </script>
</body>
</html>
"""

REDOC_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Medical AI System - API Documentation</title>
    <meta charset="utf-8"/>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <link href="https://fonts.googleapis.com/css?family=Montserrat:300,400,700|Roboto:300,400,700" rel="stylesheet">
    <style>
        body { margin: 0; padding: 0; }
    </style>
</head>
<body>
    <redoc spec-url="/api/swagger.json"></redoc>
    <script src="https://cdn.jsdelivr.net/npm/redoc@2.0.0/bundles/redoc.standalone.js"></script>
</body>
</html>
"""

# API Specifications
MAIN_API_SPEC = {
    "openapi": "3.0.0",
    "info": {
        "title": "Medical AI System - Main API",
        "description": "Main API for medical AI system with diabetes prediction and patient management",
        "version": "2.0.0",
        "contact": {
            "name": "Medical AI Team",
            "email": "support@medical-ai.com"
        }
    },
    "servers": [
        {"url": "http://localhost:8080", "description": "Development server"},
        {"url": "https://api.medical-ai.com", "description": "Production server"}
    ],
    "paths": {
        "/api/health": {
            "get": {
                "summary": "Health Check",
                "description": "Check system health status",
                "responses": {
                    "200": {
                        "description": "System is healthy",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "status": {"type": "string"},
                                        "timestamp": {"type": "string"},
                                        "version": {"type": "string"}
                                    }
                                }
                            }
                        }
                    }
                }
            }
        },
        "/api/auth/login": {
            "post": {
                "summary": "User Login",
                "description": "Authenticate user and return JWT token",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "email": {"type": "string", "format": "email"},
                                    "password": {"type": "string", "minLength": 6}
                                },
                                "required": ["email", "password"]
                            }
                        }
                    }
                },
                "responses": {
                    "200": {
                        "description": "Login successful",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "access_token": {"type": "string"},
                                        "token_type": {"type": "string"},
                                        "user": {
                                            "type": "object",
                                            "properties": {
                                                "id": {"type": "integer"},
                                                "email": {"type": "string"},
                                                "name": {"type": "string"},
                                                "role": {"type": "string"}
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    },
                    "401": {"description": "Invalid credentials"}
                }
            }
        },
        "/api/predict": {
            "post": {
                "summary": "Predict Diabetes Risk",
                "description": "Predict diabetes risk based on patient data",
                "security": [{"bearerAuth": []}],
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "age": {"type": "integer", "minimum": 1, "maximum": 120},
                                    "glucose": {"type": "number", "minimum": 50, "maximum": 500},
                                    "bmi": {"type": "number", "minimum": 10, "maximum": 60},
                                    "blood_pressure": {"type": "number", "minimum": 60, "maximum": 250},
                                    "smoking": {"type": "boolean"},
                                    "family_history": {"type": "boolean"}
                                },
                                "required": ["age", "glucose", "bmi", "blood_pressure", "smoking", "family_history"]
                            }
                        }
                    }
                },
                "responses": {
                    "200": {
                        "description": "Prediction successful",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "diabetes_probability": {"type": "number"},
                                        "risk_level": {"type": "string", "enum": ["منخفض", "متوسط", "عالي"]},
                                        "recommendations": {"type": "array", "items": {"type": "string"}}
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    },
    "components": {
        "securitySchemes": {
            "bearerAuth": {
                "type": "http",
                "scheme": "bearer",
                "bearerFormat": "JWT"
            }
        }
    }
}

AUTOML_API_SPEC = {
    "openapi": "3.0.0",
    "info": {
        "title": "Medical AI System - AutoML API",
        "description": "AutoML and Meta-Learning API for automated model training and prediction",
        "version": "1.0.0"
    },
    "paths": {
        "/train": {
            "post": {
                "summary": "Train AutoML Model",
                "description": "Train automated machine learning model",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "data_type": {"type": "string"},
                                    "features": {"type": "array", "items": {"type": "string"}},
                                    "target": {"type": "string"},
                                    "algorithm": {"type": "string", "default": "auto"}
                                }
                            }
                        }
                    }
                },
                "responses": {
                    "200": {
                        "description": "Model trained successfully",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "model_id": {"type": "string"},
                                        "accuracy": {"type": "number"},
                                        "training_time": {"type": "number"}
                                    }
                                }
                            }
                        }
                    }
                }
            }
        },
        "/predict/{model_id}": {
            "post": {
                "summary": "Make Prediction",
                "description": "Make prediction using trained model",
                "parameters": [
                    {
                        "name": "model_id",
                        "in": "path",
                        "required": True,
                        "schema": {"type": "string"}
                    }
                ],
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "additionalProperties": True
                            }
                        }
                    }
                },
                "responses": {
                    "200": {
                        "description": "Prediction successful",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "prediction": {"type": "any"},
                                        "explanation": {"type": "object"},
                                        "confidence": {"type": "number"}
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

SECURITY_API_SPEC = {
    "openapi": "3.0.0",
    "info": {
        "title": "Medical AI System - Security API",
        "description": "Zero Trust Architecture and Anomaly Detection API",
        "version": "1.0.0"
    },
    "paths": {
        "/auth/login": {
            "post": {
                "summary": "Security Login",
                "description": "Login with Zero Trust authentication",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "username": {"type": "string"},
                                    "password": {"type": "string"},
                                    "device_id": {"type": "string"},
                                    "location": {"type": "string"}
                                }
                            }
                        }
                    }
                },
                "responses": {
                    "200": {
                        "description": "Login successful",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "access_token": {"type": "string"},
                                        "trust_score": {"type": "number"}
                                    }
                                }
                            }
                        }
                    }
                }
            }
        },
        "/security/anomaly-detect": {
            "post": {
                "summary": "Detect Anomalies",
                "description": "Detect anomalies in medical data",
                "security": [{"bearerAuth": []}],
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "data_type": {"type": "string"},
                                    "data": {"type": "array", "items": {"type": "object"}}
                                }
                            }
                        }
                    }
                },
                "responses": {
                    "200": {
                        "description": "Anomaly detection completed",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "anomalies_detected": {"type": "integer"},
                                        "anomaly_percentage": {"type": "number"},
                                        "risk_level": {"type": "string"}
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    },
    "components": {
        "securitySchemes": {
            "bearerAuth": {
                "type": "http",
                "scheme": "bearer",
                "bearerFormat": "JWT"
            }
        }
    }
}

ANALYTICS_API_SPEC = {
    "openapi": "3.0.0",
    "info": {
        "title": "Medical AI System - Analytics API",
        "description": "DataOps and Analytics API for data quality and analysis",
        "version": "1.0.0"
    },
    "paths": {
        "/data/quality": {
            "post": {
                "summary": "Assess Data Quality",
                "description": "Assess quality of medical data",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "data_type": {"type": "string"},
                                    "data": {"type": "array", "items": {"type": "object"}}
                                }
                            }
                        }
                    }
                },
                "responses": {
                    "200": {
                        "description": "Quality assessment completed",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "completeness": {"type": "number"},
                                        "accuracy": {"type": "number"},
                                        "consistency": {"type": "number"},
                                        "overall_score": {"type": "number"}
                                    }
                                }
                            }
                        }
                    }
                }
            }
        },
        "/analytics/trend": {
            "post": {
                "summary": "Trend Analysis",
                "description": "Perform trend analysis on time series data",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "data": {"type": "array", "items": {"type": "object"}},
                                    "time_column": {"type": "string"},
                                    "value_column": {"type": "string"}
                                }
                            }
                        }
                    }
                },
                "responses": {
                    "200": {
                        "description": "Trend analysis completed",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "trend_direction": {"type": "string"},
                                        "trend_strength": {"type": "number"},
                                        "seasonality": {"type": "boolean"}
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

class SwaggerIntegration:
    """Swagger UI and Redoc integration for all APIs"""
    
    def __init__(self):
        self.app = Flask(__name__)
        CORS(self.app)
        self._setup_routes()
    
    def _setup_routes(self):
        """Setup API documentation routes"""
        
        # Main API Documentation
        @self.app.route('/docs/main')
        def main_swagger_ui():
            return SWAGGER_UI_TEMPLATE
        
        @self.app.route('/docs/main/redoc')
        def main_redoc():
            return REDOC_TEMPLATE
        
        @self.app.route('/api/main/swagger.json')
        def main_swagger_json():
            return jsonify(MAIN_API_SPEC)
        
        # AutoML API Documentation
        @self.app.route('/docs/automl')
        def automl_swagger_ui():
            return SWAGGER_UI_TEMPLATE.replace('/api/swagger.json', '/api/automl/swagger.json')
        
        @self.app.route('/docs/automl/redoc')
        def automl_redoc():
            return REDOC_TEMPLATE.replace('/api/swagger.json', '/api/automl/swagger.json')
        
        @self.app.route('/api/automl/swagger.json')
        def automl_swagger_json():
            return jsonify(AUTOML_API_SPEC)
        
        # Security API Documentation
        @self.app.route('/docs/security')
        def security_swagger_ui():
            return SWAGGER_UI_TEMPLATE.replace('/api/swagger.json', '/api/security/swagger.json')
        
        @self.app.route('/docs/security/redoc')
        def security_redoc():
            return REDOC_TEMPLATE.replace('/api/swagger.json', '/api/security/swagger.json')
        
        @self.app.route('/api/security/swagger.json')
        def security_swagger_json():
            return jsonify(SECURITY_API_SPEC)
        
        # Analytics API Documentation
        @self.app.route('/docs/analytics')
        def analytics_swagger_ui():
            return SWAGGER_UI_TEMPLATE.replace('/api/swagger.json', '/api/analytics/swagger.json')
        
        @self.app.route('/docs/analytics/redoc')
        def analytics_redoc():
            return REDOC_TEMPLATE.replace('/api/swagger.json', '/api/analytics/swagger.json')
        
        @self.app.route('/api/analytics/swagger.json')
        def analytics_swagger_json():
            return jsonify(ANALYTICS_API_SPEC)
        
        # Unified Documentation Hub
        @self.app.route('/docs')
        def docs_hub():
            return """
            <!DOCTYPE html>
            <html>
            <head>
                <title>Medical AI System - API Documentation Hub</title>
                <style>
                    body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
                    .container { max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
                    h1 { color: #2c3e50; text-align: center; margin-bottom: 40px; }
                    .api-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }
                    .api-card { border: 1px solid #ddd; border-radius: 8px; padding: 20px; background: #fafafa; }
                    .api-card h3 { color: #34495e; margin-top: 0; }
                    .api-card p { color: #7f8c8d; margin-bottom: 15px; }
                    .api-links { display: flex; gap: 10px; }
                    .api-links a { padding: 8px 16px; text-decoration: none; border-radius: 4px; font-size: 14px; }
                    .swagger-btn { background: #85ea2d; color: white; }
                    .redoc-btn { background: #2c3e50; color: white; }
                    .swagger-btn:hover { background: #6bc91a; }
                    .redoc-btn:hover { background: #1a252f; }
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>🏥 Medical AI System - API Documentation Hub</h1>
                    <div class="api-grid">
                        <div class="api-card">
                            <h3>📊 Main API</h3>
                            <p>Core medical AI functionality including patient management, diabetes prediction, and authentication.</p>
                            <div class="api-links">
                                <a href="/docs/main" class="swagger-btn">Swagger UI</a>
                                <a href="/docs/main/redoc" class="redoc-btn">Redoc</a>
                            </div>
                        </div>
                        <div class="api-card">
                            <h3>🤖 AutoML API</h3>
                            <p>Automated machine learning, model training, and prediction with explainable AI features.</p>
                            <div class="api-links">
                                <a href="/docs/automl" class="swagger-btn">Swagger UI</a>
                                <a href="/docs/automl/redoc" class="redoc-btn">Redoc</a>
                            </div>
                        </div>
                        <div class="api-card">
                            <h3>🔒 Security API</h3>
                            <p>Zero Trust Architecture, anomaly detection, and security monitoring features.</p>
                            <div class="api-links">
                                <a href="/docs/security" class="swagger-btn">Swagger UI</a>
                                <a href="/docs/security/redoc" class="redoc-btn">Redoc</a>
                            </div>
                        </div>
                        <div class="api-card">
                            <h3>📈 Analytics API</h3>
                            <p>DataOps, quality assessment, trend analysis, and predictive analytics.</p>
                            <div class="api-links">
                                <a href="/docs/analytics" class="swagger-btn">Swagger UI</a>
                                <a href="/docs/analytics/redoc" class="redoc-btn">Redoc</a>
                            </div>
                        </div>
                    </div>
                </div>
            </body>
            </html>
            """
    
    def run(self, host='0.0.0.0', port=8081, debug=False):
        """Run the documentation server"""
        print(f"📚 API Documentation Hub running at: http://{host}:{port}/docs")
        print(f"📊 Main API Docs: http://{host}:{port}/docs/main")
        print(f"🤖 AutoML API Docs: http://{host}:{port}/docs/automl")
        print(f"🔒 Security API Docs: http://{host}:{port}/docs/security")
        print(f"📈 Analytics API Docs: http://{host}:{port}/docs/analytics")
        self.app.run(host=host, port=port, debug=debug)

def main():
    """Main entry point"""
    docs_server = SwaggerIntegration()
    docs_server.run()

if __name__ == "__main__":
    main() 