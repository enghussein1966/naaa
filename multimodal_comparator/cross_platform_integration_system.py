#!/usr/bin/env python3
"""
Cross-Platform Integration System
نظام التكامل الشامل عبر جميع المنصات
"""

import asyncio
import aiohttp
import websockets
import json
import logging
import ssl
import certifi
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass
from datetime import datetime, timedelta
import hashlib
import hmac
import base64
import uuid
from pathlib import Path
import platform
import subprocess
import threading
import queue
import time

# Database and API
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import sqlite3
import psycopg2
import redis
import pymongo

# AI/ML
import numpy as np
import pandas as pd
import joblib
import pickle

# Security
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import jwt

# Platform Detection
import sys
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PlatformType:
    """Platform types enumeration"""
    LINUX = "linux"
    WINDOWS = "windows"
    MACOS = "macos"
    ANDROID = "android"
    IOS = "ios"
    WEB = "web"

@dataclass
class PlatformConfig:
    """Platform configuration"""
    platform_type: str
    api_endpoint: str
    websocket_endpoint: str
    database_url: str
    sync_interval: int
    max_retries: int
    timeout: int
    encryption_key: str

@dataclass
class SyncData:
    """Data synchronization structure"""
    data_id: str
    platform_source: str
    data_type: str
    payload: Dict[str, Any]
    timestamp: datetime
    version: str
    checksum: str

class CrossPlatformDatabase:
    """Unified database interface for all platforms"""
    
    def __init__(self):
        self.connections = {}
        self.platform_configs = self._load_platform_configs()
        self._init_connections()
    
    def _load_platform_configs(self) -> Dict[str, PlatformConfig]:
        """Load platform-specific configurations"""
        return {
            PlatformType.LINUX: PlatformConfig(
                platform_type=PlatformType.LINUX,
                api_endpoint="http://localhost:5000/api",
                websocket_endpoint="ws://localhost:5000/ws",
                database_url="sqlite:///linux_medical.db",
                sync_interval=30,
                max_retries=3,
                timeout=30,
                encryption_key="linux_key_2024"
            ),
            PlatformType.WINDOWS: PlatformConfig(
                platform_type=PlatformType.WINDOWS,
                api_endpoint="http://localhost:5001/api",
                websocket_endpoint="ws://localhost:5001/ws",
                database_url="sqlite:///windows_medical.db",
                sync_interval=30,
                max_retries=3,
                timeout=30,
                encryption_key="windows_key_2024"
            ),
            PlatformType.MACOS: PlatformConfig(
                platform_type=PlatformType.MACOS,
                api_endpoint="http://localhost:5002/api",
                websocket_endpoint="ws://localhost:5002/ws",
                database_url="sqlite:///macos_medical.db",
                sync_interval=30,
                max_retries=3,
                timeout=30,
                encryption_key="macos_key_2024"
            ),
            PlatformType.ANDROID: PlatformConfig(
                platform_type=PlatformType.ANDROID,
                api_endpoint="https://api.medical-ai.com/android",
                websocket_endpoint="wss://api.medical-ai.com/android/ws",
                database_url="mongodb://localhost:27017/android_medical",
                sync_interval=60,
                max_retries=5,
                timeout=60,
                encryption_key="android_key_2024"
            ),
            PlatformType.IOS: PlatformConfig(
                platform_type=PlatformType.IOS,
                api_endpoint="https://api.medical-ai.com/ios",
                websocket_endpoint="wss://api.medical-ai.com/ios/ws",
                database_url="mongodb://localhost:27017/ios_medical",
                sync_interval=60,
                max_retries=5,
                timeout=60,
                encryption_key="ios_key_2024"
            ),
            PlatformType.WEB: PlatformConfig(
                platform_type=PlatformType.WEB,
                api_endpoint="https://api.medical-ai.com/web",
                websocket_endpoint="wss://api.medical-ai.com/web/ws",
                database_url="postgresql://user:pass@localhost:5432/web_medical",
                sync_interval=15,
                max_retries=3,
                timeout=30,
                encryption_key="web_key_2024"
            )
        }
    
    def _init_connections(self):
        """Initialize database connections for all platforms"""
        for platform_type, config in self.platform_configs.items():
            try:
                if platform_type in [PlatformType.LINUX, PlatformType.WINDOWS, PlatformType.MACOS]:
                    # SQLite for desktop platforms
                    self.connections[platform_type] = sqlite3.connect(
                        config.database_url.replace("sqlite:///", ""),
                        check_same_thread=False
                    )
                elif platform_type in [PlatformType.ANDROID, PlatformType.IOS]:
                    # MongoDB for mobile platforms
                    self.connections[platform_type] = pymongo.MongoClient(config.database_url)
                elif platform_type == PlatformType.WEB:
                    # PostgreSQL for web platform
                    self.connections[platform_type] = psycopg2.connect(config.database_url)
                
                logger.info(f"Database connection established for {platform_type}")
            except Exception as e:
                logger.error(f"Failed to connect to database for {platform_type}: {e}")
    
    async def sync_data_across_platforms(self, data: SyncData):
        """Synchronize data across all platforms"""
        for platform_type, config in self.platform_configs.items():
            if platform_type != data.platform_source:
                try:
                    await self._send_data_to_platform(platform_type, data)
                    logger.info(f"Data synced to {platform_type}")
                except Exception as e:
                    logger.error(f"Failed to sync data to {platform_type}: {e}")
    
    async def _send_data_to_platform(self, platform_type: str, data: SyncData):
        """Send data to specific platform"""
        config = self.platform_configs[platform_type]
        
        # Encrypt data
        encrypted_payload = self._encrypt_data(data.payload, config.encryption_key)
        
        # Prepare request
        request_data = {
            "data_id": data.data_id,
            "platform_source": data.platform_source,
            "data_type": data.data_type,
            "payload": encrypted_payload,
            "timestamp": data.timestamp.isoformat(),
            "version": data.version,
            "checksum": data.checksum
        }
        
        # Send via HTTP API
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{config.api_endpoint}/sync",
                json=request_data,
                timeout=aiohttp.ClientTimeout(total=config.timeout)
            ) as response:
                if response.status != 200:
                    raise Exception(f"Sync failed with status {response.status}")

class CrossPlatformAPI:
    """Unified API for all platforms"""
    
    def __init__(self):
        self.app = Flask(__name__)
        CORS(self.app)
        self.socketio = SocketIO(self.app, cors_allowed_origins="*")
        self.database = CrossPlatformDatabase()
        self._setup_routes()
        self._setup_websockets()
    
    def _setup_routes(self):
        """Setup API routes"""
        
        @self.app.route('/api/health', methods=['GET'])
        def health_check():
            """Health check endpoint"""
            return jsonify({
                "status": "healthy",
                "timestamp": datetime.now().isoformat(),
                "platform": platform.system(),
                "version": "2.0.0"
            })
        
        @self.app.route('/api/sync', methods=['POST'])
        async def sync_data():
            """Synchronize data across platforms"""
            try:
                data = request.json
                
                # Validate data
                if not self._validate_sync_data(data):
                    return jsonify({"error": "Invalid data format"}), 400
                
                # Decrypt payload
                platform_config = self.database.platform_configs.get(data['platform_source'])
                if not platform_config:
                    return jsonify({"error": "Unknown platform"}), 400
                
                decrypted_payload = self._decrypt_data(data['payload'], platform_config.encryption_key)
                
                # Store in local database
                await self._store_synced_data(data, decrypted_payload)
                
                return jsonify({"status": "success", "message": "Data synced successfully"})
            
            except Exception as e:
                logger.error(f"Sync error: {e}")
                return jsonify({"error": str(e)}), 500
        
        @self.app.route('/api/medical/predict', methods=['POST'])
        async def medical_predict():
            """Medical prediction endpoint"""
            try:
                data = request.json
                platform_type = request.headers.get('X-Platform-Type', 'unknown')
                
                # Process prediction
                result = await self._process_medical_prediction(data, platform_type)
                
                return jsonify(result)
            
            except Exception as e:
                logger.error(f"Prediction error: {e}")
                return jsonify({"error": str(e)}), 500
        
        @self.app.route('/api/medical/analyze', methods=['POST'])
        async def medical_analyze():
            """Medical analysis endpoint"""
            try:
                data = request.json
                platform_type = request.headers.get('X-Platform-Type', 'unknown')
                
                # Process analysis
                result = await self._process_medical_analysis(data, platform_type)
                
                return jsonify(result)
            
            except Exception as e:
                logger.error(f"Analysis error: {e}")
                return jsonify({"error": str(e)}), 500
    
    def _setup_websockets(self):
        """Setup WebSocket handlers"""
        
        @self.socketio.on('connect')
        def handle_connect():
            """Handle client connection"""
            platform_type = request.args.get('platform', 'unknown')
            logger.info(f"Client connected from {platform_type}")
            emit('connected', {'status': 'connected', 'platform': platform_type})
        
        @self.socketio.on('disconnect')
        def handle_disconnect():
            """Handle client disconnection"""
            logger.info("Client disconnected")
        
        @self.socketio.on('medical_data')
        def handle_medical_data(data):
            """Handle real-time medical data"""
            try:
                platform_type = data.get('platform_type', 'unknown')
                medical_data = data.get('data', {})
                
                # Process real-time data
                result = self._process_realtime_medical_data(medical_data, platform_type)
                
                # Broadcast to all connected clients
                emit('medical_update', result, broadcast=True)
                
            except Exception as e:
                logger.error(f"WebSocket error: {e}")
                emit('error', {'error': str(e)})
    
    def _validate_sync_data(self, data: Dict) -> bool:
        """Validate sync data format"""
        required_fields = ['data_id', 'platform_source', 'data_type', 'payload', 'timestamp', 'version', 'checksum']
        return all(field in data for field in required_fields)
    
    def _encrypt_data(self, data: Dict, key: str) -> str:
        """Encrypt data"""
        # Generate key from password
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b'medical_ai_salt',
            iterations=100000,
        )
        key_bytes = base64.urlsafe_b64encode(kdf.derive(key.encode()))
        
        # Encrypt data
        f = Fernet(key_bytes)
        encrypted_data = f.encrypt(json.dumps(data).encode())
        return base64.urlsafe_b64encode(encrypted_data).decode()
    
    def _decrypt_data(self, encrypted_data: str, key: str) -> Dict:
        """Decrypt data"""
        # Generate key from password
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b'medical_ai_salt',
            iterations=100000,
        )
        key_bytes = base64.urlsafe_b64encode(kdf.derive(key.encode()))
        
        # Decrypt data
        f = Fernet(key_bytes)
        decrypted_data = f.decrypt(base64.urlsafe_b64decode(encrypted_data))
        return json.loads(decrypted_data.decode())
    
    async def _store_synced_data(self, data: Dict, decrypted_payload: Dict):
        """Store synced data in local database"""
        # Implementation depends on database type
        pass
    
    async def _process_medical_prediction(self, data: Dict, platform_type: str) -> Dict:
        """Process medical prediction"""
        # Load appropriate model for platform
        model = self._load_platform_model(platform_type)
        
        # Make prediction
        prediction = model.predict(data['features'])
        
        return {
            "prediction": prediction,
            "confidence": model.predict_proba(data['features']).max(),
            "platform": platform_type,
            "timestamp": datetime.now().isoformat()
        }
    
    async def _process_medical_analysis(self, data: Dict, platform_type: str) -> Dict:
        """Process medical analysis"""
        # Perform analysis based on data type
        analysis_type = data.get('analysis_type', 'general')
        
        if analysis_type == 'blood_analysis':
            result = self._analyze_blood_data(data['blood_data'])
        elif analysis_type == 'heart_disease':
            result = self._analyze_heart_data(data['heart_data'])
        else:
            result = self._analyze_general_data(data['general_data'])
        
        return {
            "analysis": result,
            "platform": platform_type,
            "timestamp": datetime.now().isoformat()
        }
    
    def _process_realtime_medical_data(self, data: Dict, platform_type: str) -> Dict:
        """Process real-time medical data"""
        # Process real-time data
        processed_data = {
            "patient_id": data.get('patient_id'),
            "vitals": data.get('vitals', {}),
            "alerts": self._check_alerts(data.get('vitals', {})),
            "platform": platform_type,
            "timestamp": datetime.now().isoformat()
        }
        
        return processed_data
    
    def _load_platform_model(self, platform_type: str):
        """Load platform-specific model"""
        # Load appropriate model based on platform
        model_path = f"models/{platform_type}_model.pkl"
        try:
            return joblib.load(model_path)
        except FileNotFoundError:
            # Return default model if platform-specific model not found
            return joblib.load("models/default_model.pkl")
    
    def _analyze_blood_data(self, blood_data: Dict) -> Dict:
        """Analyze blood data"""
        # Implement blood analysis logic
        return {
            "hemoglobin": blood_data.get('hemoglobin', 0),
            "white_blood_cells": blood_data.get('wbc', 0),
            "platelets": blood_data.get('platelets', 0),
            "analysis": "Normal" if blood_data.get('hemoglobin', 0) > 12 else "Low"
        }
    
    def _analyze_heart_data(self, heart_data: Dict) -> Dict:
        """Analyze heart data"""
        # Implement heart analysis logic
        return {
            "heart_rate": heart_data.get('heart_rate', 0),
            "blood_pressure": heart_data.get('blood_pressure', {}),
            "ecg_analysis": "Normal" if heart_data.get('heart_rate', 0) < 100 else "Elevated"
        }
    
    def _analyze_general_data(self, general_data: Dict) -> Dict:
        """Analyze general medical data"""
        # Implement general analysis logic
        return {
            "temperature": general_data.get('temperature', 0),
            "weight": general_data.get('weight', 0),
            "height": general_data.get('height', 0),
            "bmi": self._calculate_bmi(general_data.get('weight', 0), general_data.get('height', 0))
        }
    
    def _calculate_bmi(self, weight: float, height: float) -> float:
        """Calculate BMI"""
        if height > 0:
            return weight / ((height / 100) ** 2)
        return 0
    
    def _check_alerts(self, vitals: Dict) -> List[str]:
        """Check for medical alerts"""
        alerts = []
        
        if vitals.get('heart_rate', 0) > 120:
            alerts.append("High heart rate detected")
        
        if vitals.get('temperature', 0) > 38:
            alerts.append("Fever detected")
        
        if vitals.get('blood_pressure_systolic', 0) > 140:
            alerts.append("High blood pressure detected")
        
        return alerts
    
    def run(self, host: str = '0.0.0.0', port: int = 5000, debug: bool = False):
        """Run the API server"""
        logger.info(f"Starting Cross-Platform API Server on {host}:{port}")
        self.socketio.run(self.app, host=host, port=port, debug=debug)

class CrossPlatformSync:
    """Cross-platform synchronization manager"""
    
    def __init__(self):
        self.sync_queue = queue.Queue()
        self.sync_thread = None
        self.running = False
        self.database = CrossPlatformDatabase()
    
    def start_sync(self):
        """Start synchronization process"""
        self.running = True
        self.sync_thread = threading.Thread(target=self._sync_worker)
        self.sync_thread.start()
        logger.info("Cross-platform sync started")
    
    def stop_sync(self):
        """Stop synchronization process"""
        self.running = False
        if self.sync_thread:
            self.sync_thread.join()
        logger.info("Cross-platform sync stopped")
    
    def _sync_worker(self):
        """Synchronization worker thread"""
        while self.running:
            try:
                # Process sync queue
                while not self.sync_queue.empty():
                    sync_data = self.sync_queue.get_nowait()
                    asyncio.run(self.database.sync_data_across_platforms(sync_data))
                
                time.sleep(5)  # Check every 5 seconds
                
            except Exception as e:
                logger.error(f"Sync worker error: {e}")
                time.sleep(10)  # Wait longer on error
    
    def add_sync_data(self, data: SyncData):
        """Add data to sync queue"""
        self.sync_queue.put(data)

def get_cross_platform_system() -> CrossPlatformAPI:
    """Get cross-platform system instance"""
    return CrossPlatformAPI()

def init_cross_platform_system() -> CrossPlatformAPI:
    """Initialize cross-platform system"""
    return CrossPlatformAPI()

if __name__ == "__main__":
    # Initialize and run cross-platform system
    system = init_cross_platform_system()
    system.run(debug=True) 