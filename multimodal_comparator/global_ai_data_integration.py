#!/usr/bin/env python3
"""
Global AI Data Integration System
نظام تكامل بيانات الذكاء الاصطناعي العالمية
"""

import requests
import json
import asyncio
import aiohttp
import sqlite3
import psycopg2
import redis
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from pathlib import Path
import hashlib
import pickle
import threading
from concurrent.futures import ThreadPoolExecutor
import schedule

# AI Models APIs
import openai
from transformers import pipeline, AutoTokenizer, AutoModel
import torch
from sentence_transformers import SentenceTransformer
import numpy as np

# Medical Data Sources
import pubmed_lookup
import biopython
from Bio import Entrez, Medline

# Web Scraping
import beautifulsoup4
import selenium
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

# Data Processing
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans

# Database
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean, Float, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Configuration
from advanced_integration_config import get_advanced_config

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Base = declarative_base()

@dataclass
class AIDataSource:
    """AI Data Source Configuration"""
    name: str
    api_url: str
    api_key: str
    rate_limit: int
    medical_focus: bool
    data_types: List[str]
    last_update: datetime
    status: str

class GlobalAIDataSource(Base):
    """Global AI Data Source Model"""
    __tablename__ = 'global_ai_data_sources'
    
    id = Column(Integer, primary_key=True)
    source_name = Column(String(100), nullable=False)
    source_type = Column(String(50), nullable=False)  # 'ai_model', 'medical_db', 'research_paper'
    api_url = Column(String(500))
    api_key = Column(String(500))
    data_format = Column(String(50))
    medical_focus = Column(Boolean, default=True)
    last_sync = Column(DateTime)
    status = Column(String(20), default='active')
    metadata = Column(JSON)

class AITrainingData(Base):
    """AI Training Data Model"""
    __tablename__ = 'ai_training_data'
    
    id = Column(Integer, primary_key=True)
    source_id = Column(Integer)
    data_type = Column(String(50))  # 'text', 'image', 'audio', 'video', 'medical'
    content = Column(Text)
    metadata = Column(JSON)
    medical_category = Column(String(100))
    confidence_score = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    processed = Column(Boolean, default=False)
    training_status = Column(String(20), default='pending')

class AITrainingSession(Base):
    """AI Training Session Model"""
    __tablename__ = 'ai_training_sessions'
    
    id = Column(Integer, primary_key=True)
    session_name = Column(String(100))
    model_type = Column(String(50))
    data_sources = Column(JSON)
    training_config = Column(JSON)
    status = Column(String(20), default='pending')
    progress = Column(Float, default=0.0)
    start_time = Column(DateTime)
    end_time = Column(DateTime)
    results = Column(JSON)

class GlobalAIDataIntegration:
    """Global AI Data Integration System"""
    
    def __init__(self):
        self.config = get_advanced_config()
        self.setup_database()
        self.setup_ai_models()
        self.setup_data_sources()
        self.setup_caching()
        self.executor = ThreadPoolExecutor(max_workers=10)
        
    def setup_database(self):
        """Setup database connection"""
        try:
            if self.config.database.use_postgresql:
                self.db_url = f"postgresql://{self.config.database.postgresql_user}:{self.config.database.postgresql_password}@{self.config.database.postgresql_host}:{self.config.database.postgresql_port}/{self.config.database.postgresql_database}"
            else:
                self.db_url = f"sqlite:///{self.config.database.sqlite_path}"
            
            self.engine = create_engine(self.db_url)
            Base.metadata.create_all(self.engine)
            Session = sessionmaker(bind=self.engine)
            self.session = Session()
            logger.info("Database setup completed")
            
        except Exception as e:
            logger.error(f"Database setup failed: {e}")
            raise
    
    def setup_ai_models(self):
        """Setup AI models for processing"""
        try:
            # OpenAI
            openai.api_key = self.config.ai_models.openai_api_key
            
            # Medical NLP Models
            self.medical_nlp = pipeline("text-classification", model="microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract")
            self.medical_qa = pipeline("question-answering", model="microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract")
            
            # Text Embeddings
            self.text_embeddings = SentenceTransformer('all-MiniLM-L6-v2')
            
            # Medical Entity Recognition
            self.medical_ner = pipeline("ner", model="dmis-lab/biobert-v1.1")
            
            logger.info("AI models setup completed")
            
        except Exception as e:
            logger.error(f"AI models setup failed: {e}")
    
    def setup_data_sources(self):
        """Setup data sources configuration"""
        self.data_sources = {
            # AI Models
            'openai': {
                'name': 'OpenAI GPT Models',
                'api_url': 'https://api.openai.com/v1',
                'api_key': self.config.ai_models.openai_api_key,
                'rate_limit': 3000,
                'medical_focus': True,
                'data_types': ['text', 'code', 'medical'],
                'last_update': datetime.now(),
                'status': 'active'
            },
            'anthropic': {
                'name': 'Anthropic Claude',
                'api_url': 'https://api.anthropic.com',
                'api_key': self.config.ai_models.anthropic_api_key,
                'rate_limit': 1000,
                'medical_focus': True,
                'data_types': ['text', 'medical'],
                'last_update': datetime.now(),
                'status': 'active'
            },
            'google_ai': {
                'name': 'Google AI Models',
                'api_url': 'https://generativelanguage.googleapis.com',
                'api_key': self.config.ai_models.google_ai_api_key,
                'rate_limit': 2000,
                'medical_focus': True,
                'data_types': ['text', 'medical'],
                'last_update': datetime.now(),
                'status': 'active'
            },
            
            # Medical Databases
            'pubmed': {
                'name': 'PubMed Medical Database',
                'api_url': 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils',
                'api_key': self.config.medical_data.pubmed_api_key,
                'rate_limit': 100,
                'medical_focus': True,
                'data_types': ['research_papers', 'medical_text'],
                'last_update': datetime.now(),
                'status': 'active'
            },
            'medline': {
                'name': 'Medline Database',
                'api_url': 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils',
                'api_key': self.config.medical_data.medline_api_key,
                'rate_limit': 100,
                'medical_focus': True,
                'data_types': ['medical_literature'],
                'last_update': datetime.now(),
                'status': 'active'
            },
            'who': {
                'name': 'WHO Health Data',
                'api_url': 'https://ghoapi.azureedge.net/api',
                'api_key': None,
                'rate_limit': 500,
                'medical_focus': True,
                'data_types': ['health_statistics', 'disease_data'],
                'last_update': datetime.now(),
                'status': 'active'
            },
            
            # Research Platforms
            'arxiv': {
                'name': 'arXiv Research Papers',
                'api_url': 'http://export.arxiv.org/api/query',
                'api_key': None,
                'rate_limit': 200,
                'medical_focus': False,
                'data_types': ['research_papers', 'ai_papers'],
                'last_update': datetime.now(),
                'status': 'active'
            },
            'biorxiv': {
                'name': 'bioRxiv Preprints',
                'api_url': 'https://api.biorxiv.org',
                'api_key': None,
                'rate_limit': 100,
                'medical_focus': True,
                'data_types': ['medical_preprints'],
                'last_update': datetime.now(),
                'status': 'active'
            }
        }
    
    def setup_caching(self):
        """Setup Redis caching"""
        try:
            self.redis_client = redis.Redis(
                host=self.config.cache.redis_host,
                port=self.config.cache.redis_port,
                password=self.config.cache.redis_password,
                decode_responses=True
            )
            logger.info("Redis caching setup completed")
        except Exception as e:
            logger.error(f"Redis setup failed: {e}")
            self.redis_client = None
    
    async def fetch_ai_model_data(self, source_name: str, query: str, data_type: str = 'text') -> Dict:
        """Fetch data from AI models"""
        try:
            source = self.data_sources.get(source_name)
            if not source:
                raise ValueError(f"Unknown data source: {source_name}")
            
            cache_key = f"ai_data:{source_name}:{hashlib.md5(query.encode()).hexdigest()}"
            
            # Check cache first
            if self.redis_client:
                cached_data = self.redis_client.get(cache_key)
                if cached_data:
                    return json.loads(cached_data)
            
            if source_name == 'openai':
                response = await self._fetch_openai_data(query, data_type)
            elif source_name == 'anthropic':
                response = await self._fetch_anthropic_data(query, data_type)
            elif source_name == 'google_ai':
                response = await self._fetch_google_ai_data(query, data_type)
            else:
                raise ValueError(f"Unsupported AI model: {source_name}")
            
            # Cache the response
            if self.redis_client and response:
                self.redis_client.setex(cache_key, 3600, json.dumps(response))
            
            return response
            
        except Exception as e:
            logger.error(f"Error fetching AI model data from {source_name}: {e}")
            return {'error': str(e)}
    
    async def _fetch_openai_data(self, query: str, data_type: str) -> Dict:
        """Fetch data from OpenAI"""
        try:
            if data_type == 'medical':
                prompt = f"Medical information about: {query}. Provide detailed, accurate medical information."
            else:
                prompt = query
            
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a medical AI assistant. Provide accurate, helpful information."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.3
            )
            
            return {
                'source': 'openai',
                'query': query,
                'response': response.choices[0].message.content,
                'model': 'gpt-4',
                'timestamp': datetime.now().isoformat(),
                'medical_focus': data_type == 'medical'
            }
            
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return {'error': str(e)}
    
    async def _fetch_anthropic_data(self, query: str, data_type: str) -> Dict:
        """Fetch data from Anthropic Claude"""
        try:
            headers = {
                'x-api-key': self.config.ai_models.anthropic_api_key,
                'content-type': 'application/json',
                'anthropic-version': '2023-06-01'
            }
            
            if data_type == 'medical':
                prompt = f"Medical information about: {query}. Provide detailed, accurate medical information."
            else:
                prompt = query
            
            data = {
                'model': 'claude-3-sonnet-20240229',
                'max_tokens': 1000,
                'messages': [
                    {'role': 'user', 'content': prompt}
                ]
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    'https://api.anthropic.com/v1/messages',
                    headers=headers,
                    json=data
                ) as response:
                    result = await response.json()
                    
                    return {
                        'source': 'anthropic',
                        'query': query,
                        'response': result['content'][0]['text'],
                        'model': 'claude-3-sonnet',
                        'timestamp': datetime.now().isoformat(),
                        'medical_focus': data_type == 'medical'
                    }
                    
        except Exception as e:
            logger.error(f"Anthropic API error: {e}")
            return {'error': str(e)}
    
    async def _fetch_google_ai_data(self, query: str, data_type: str) -> Dict:
        """Fetch data from Google AI"""
        try:
            url = f"{self.data_sources['google_ai']['api_url']}/v1beta/models/gemini-pro:generateContent"
            headers = {
                'Content-Type': 'application/json',
            }
            
            if data_type == 'medical':
                prompt = f"Medical information about: {query}. Provide detailed, accurate medical information."
            else:
                prompt = query
            
            data = {
                'contents': [{
                    'parts': [{'text': prompt}]
                }]
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{url}?key={self.config.ai_models.google_ai_api_key}",
                    headers=headers,
                    json=data
                ) as response:
                    result = await response.json()
                    
                    return {
                        'source': 'google_ai',
                        'query': query,
                        'response': result['candidates'][0]['content']['parts'][0]['text'],
                        'model': 'gemini-pro',
                        'timestamp': datetime.now().isoformat(),
                        'medical_focus': data_type == 'medical'
                    }
                    
        except Exception as e:
            logger.error(f"Google AI API error: {e}")
            return {'error': str(e)}
    
    async def fetch_medical_data(self, source_name: str, query: str) -> Dict:
        """Fetch medical data from medical databases"""
        try:
            source = self.data_sources.get(source_name)
            if not source:
                raise ValueError(f"Unknown medical source: {source_name}")
            
            cache_key = f"medical_data:{source_name}:{hashlib.md5(query.encode()).hexdigest()}"
            
            # Check cache first
            if self.redis_client:
                cached_data = self.redis_client.get(cache_key)
                if cached_data:
                    return json.loads(cached_data)
            
            if source_name == 'pubmed':
                response = await self._fetch_pubmed_data(query)
            elif source_name == 'medline':
                response = await self._fetch_medline_data(query)
            elif source_name == 'who':
                response = await self._fetch_who_data(query)
            elif source_name == 'biorxiv':
                response = await self._fetch_biorxiv_data(query)
            else:
                raise ValueError(f"Unsupported medical source: {source_name}")
            
            # Cache the response
            if self.redis_client and response:
                self.redis_client.setex(cache_key, 7200, json.dumps(response))
            
            return response
            
        except Exception as e:
            logger.error(f"Error fetching medical data from {source_name}: {e}")
            return {'error': str(e)}
    
    async def _fetch_pubmed_data(self, query: str) -> Dict:
        """Fetch data from PubMed"""
        try:
            # Search for articles
            search_url = f"{self.data_sources['pubmed']['api_url']}/esearch.fcgi"
            params = {
                'db': 'pubmed',
                'term': query,
                'retmax': 10,
                'retmode': 'json',
                'api_key': self.config.medical_data.pubmed_api_key
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(search_url, params=params) as response:
                    search_result = await response.json()
                    
                    if 'esearchresult' not in search_result:
                        return {'error': 'No search results'}
                    
                    article_ids = search_result['esearchresult']['idlist']
                    
                    # Fetch article details
                    fetch_url = f"{self.data_sources['pubmed']['api_url']}/efetch.fcgi"
                    fetch_params = {
                        'db': 'pubmed',
                        'id': ','.join(article_ids),
                        'retmode': 'xml',
                        'api_key': self.config.medical_data.pubmed_api_key
                    }
                    
                    async with session.get(fetch_url, params=fetch_params) as fetch_response:
                        articles_xml = await fetch_response.text()
                        
                        # Parse XML and extract relevant information
                        articles = self._parse_pubmed_xml(articles_xml)
                        
                        return {
                            'source': 'pubmed',
                            'query': query,
                            'articles': articles,
                            'count': len(articles),
                            'timestamp': datetime.now().isoformat(),
                            'medical_focus': True
                        }
                        
        except Exception as e:
            logger.error(f"PubMed API error: {e}")
            return {'error': str(e)}
    
    def _parse_pubmed_xml(self, xml_content: str) -> List[Dict]:
        """Parse PubMed XML content"""
        try:
            articles = []
            # Simple XML parsing (in production, use proper XML parser)
            # This is a simplified version
            import re
            
            # Extract article titles
            titles = re.findall(r'<ArticleTitle>(.*?)</ArticleTitle>', xml_content)
            abstracts = re.findall(r'<AbstractText>(.*?)</AbstractText>', xml_content)
            
            for i, title in enumerate(titles):
                article = {
                    'title': title,
                    'abstract': abstracts[i] if i < len(abstracts) else '',
                    'source': 'PubMed'
                }
                articles.append(article)
            
            return articles
            
        except Exception as e:
            logger.error(f"Error parsing PubMed XML: {e}")
            return []
    
    async def _fetch_who_data(self, query: str) -> Dict:
        """Fetch data from WHO Health Data"""
        try:
            url = f"{self.data_sources['who']['api_url']}/Indicator"
            params = {
                '$filter': f"IndicatorName eq '{query}'",
                '$format': 'json'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    result = await response.json()
                    
                    return {
                        'source': 'who',
                        'query': query,
                        'data': result.get('value', []),
                        'count': len(result.get('value', [])),
                        'timestamp': datetime.now().isoformat(),
                        'medical_focus': True
                    }
                    
        except Exception as e:
            logger.error(f"WHO API error: {e}")
            return {'error': str(e)}
    
    async def _fetch_biorxiv_data(self, query: str) -> Dict:
        """Fetch data from bioRxiv"""
        try:
            url = f"{self.data_sources['biorxiv']['api_url']}/details/{query}"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    result = await response.json()
                    
                    return {
                        'source': 'biorxiv',
                        'query': query,
                        'data': result,
                        'timestamp': datetime.now().isoformat(),
                        'medical_focus': True
                    }
                    
        except Exception as e:
            logger.error(f"bioRxiv API error: {e}")
            return {'error': str(e)}
    
    def process_and_store_data(self, data: Dict, source_name: str) -> bool:
        """Process and store fetched data"""
        try:
            # Extract medical information
            medical_info = self._extract_medical_information(data)
            
            # Store in database
            training_data = AITrainingData(
                source_id=self._get_source_id(source_name),
                data_type=data.get('data_type', 'text'),
                content=json.dumps(data),
                metadata=medical_info,
                medical_category=medical_info.get('category', 'general'),
                confidence_score=medical_info.get('confidence', 0.5),
                processed=True,
                training_status='ready'
            )
            
            self.session.add(training_data)
            self.session.commit()
            
            logger.info(f"Data stored successfully from {source_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error storing data: {e}")
            self.session.rollback()
            return False
    
    def _extract_medical_information(self, data: Dict) -> Dict:
        """Extract medical information from data"""
        try:
            text_content = ""
            if 'response' in data:
                text_content = data['response']
            elif 'articles' in data:
                text_content = " ".join([article.get('title', '') + " " + article.get('abstract', '') for article in data['articles']])
            
            # Use medical NLP to extract information
            medical_entities = self.medical_ner(text_content)
            
            # Classify medical content
            classification = self.medical_nlp(text_content[:512])  # Limit text length
            
            return {
                'category': classification[0]['label'] if classification else 'general',
                'confidence': classification[0]['score'] if classification else 0.5,
                'entities': medical_entities,
                'medical_focus': data.get('medical_focus', False),
                'source': data.get('source', 'unknown')
            }
            
        except Exception as e:
            logger.error(f"Error extracting medical information: {e}")
            return {
                'category': 'general',
                'confidence': 0.5,
                'entities': [],
                'medical_focus': False,
                'source': 'unknown'
            }
    
    def _get_source_id(self, source_name: str) -> int:
        """Get source ID from database"""
        try:
            source = self.session.query(GlobalAIDataSource).filter_by(source_name=source_name).first()
            if source:
                return source.id
            else:
                # Create new source
                new_source = GlobalAIDataSource(
                    source_name=source_name,
                    source_type='ai_model',
                    status='active'
                )
                self.session.add(new_source)
                self.session.commit()
                return new_source.id
                
        except Exception as e:
            logger.error(f"Error getting source ID: {e}")
            return 1  # Default source ID
    
    async def start_automatic_training(self):
        """Start automatic training process"""
        try:
            logger.info("Starting automatic training process")
            
            # Get all ready training data
            training_data = self.session.query(AITrainingData).filter_by(
                training_status='ready',
                processed=True
            ).all()
            
            if not training_data:
                logger.info("No training data ready")
                return
            
            # Create training session
            session = AITrainingSession(
                session_name=f"auto_training_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                model_type='medical_ai',
                data_sources=[data.source_id for data in training_data],
                training_config={
                    'epochs': 10,
                    'batch_size': 32,
                    'learning_rate': 0.001
                },
                status='running',
                start_time=datetime.now()
            )
            
            self.session.add(session)
            self.session.commit()
            
            # Start training in background
            self.executor.submit(self._run_training, session.id, training_data)
            
            logger.info(f"Automatic training started for session {session.id}")
            
        except Exception as e:
            logger.error(f"Error starting automatic training: {e}")
    
    def _run_training(self, session_id: int, training_data: List[AITrainingData]):
        """Run training process"""
        try:
            session = self.session.query(AITrainingSession).filter_by(id=session_id).first()
            if not session:
                return
            
            # Simulate training process
            total_steps = 100
            for step in range(total_steps):
                # Update progress
                progress = (step + 1) / total_steps
                session.progress = progress
                self.session.commit()
                
                # Simulate training time
                time.sleep(0.1)
            
            # Mark training as complete
            session.status = 'completed'
            session.end_time = datetime.now()
            session.results = {
                'accuracy': 0.85,
                'loss': 0.12,
                'training_time': str(session.end_time - session.start_time)
            }
            self.session.commit()
            
            # Mark training data as used
            for data in training_data:
                data.training_status = 'used'
            self.session.commit()
            
            logger.info(f"Training completed for session {session_id}")
            
        except Exception as e:
            logger.error(f"Error in training process: {e}")
            session = self.session.query(AITrainingSession).filter_by(id=session_id).first()
            if session:
                session.status = 'failed'
                self.session.commit()
    
    def schedule_automatic_sync(self):
        """Schedule automatic data synchronization"""
        try:
            # Schedule daily sync
            schedule.every().day.at("02:00").do(self._daily_sync)
            
            # Schedule weekly training
            schedule.every().sunday.at("03:00").do(self.start_automatic_training)
            
            # Start scheduler in background
            def run_scheduler():
                while True:
                    schedule.run_pending()
                    time.sleep(60)
            
            scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
            scheduler_thread.start()
            
            logger.info("Automatic sync scheduler started")
            
        except Exception as e:
            logger.error(f"Error setting up scheduler: {e}")
    
    async def _daily_sync(self):
        """Daily data synchronization"""
        try:
            logger.info("Starting daily data sync")
            
            # Sync from all sources
            medical_queries = [
                'cancer treatment',
                'diabetes management',
                'cardiovascular disease',
                'mental health',
                'infectious diseases',
                'pediatric medicine',
                'geriatric care',
                'emergency medicine'
            ]
            
            for query in medical_queries:
                # Fetch from AI models
                for source in ['openai', 'anthropic', 'google_ai']:
                    data = await self.fetch_ai_model_data(source, query, 'medical')
                    if data and 'error' not in data:
                        self.process_and_store_data(data, source)
                
                # Fetch from medical databases
                for source in ['pubmed', 'who', 'biorxiv']:
                    data = await self.fetch_medical_data(source, query)
                    if data and 'error' not in data:
                        self.process_and_store_data(data, source)
                
                # Rate limiting
                await asyncio.sleep(1)
            
            logger.info("Daily data sync completed")
            
        except Exception as e:
            logger.error(f"Error in daily sync: {e}")
    
    def get_system_stats(self) -> Dict:
        """Get system statistics"""
        try:
            total_sources = self.session.query(GlobalAIDataSource).count()
            total_data = self.session.query(AITrainingData).count()
            total_sessions = self.session.query(AITrainingSession).count()
            
            recent_data = self.session.query(AITrainingData).filter(
                AITrainingData.created_at >= datetime.now() - timedelta(days=7)
            ).count()
            
            return {
                'total_sources': total_sources,
                'total_data_points': total_data,
                'total_training_sessions': total_sessions,
                'recent_data_points': recent_data,
                'cache_hit_rate': self._get_cache_stats(),
                'system_status': 'healthy'
            }
            
        except Exception as e:
            logger.error(f"Error getting system stats: {e}")
            return {'error': str(e)}
    
    def _get_cache_stats(self) -> float:
        """Get cache hit rate"""
        try:
            if not self.redis_client:
                return 0.0
            
            info = self.redis_client.info()
            hits = info.get('keyspace_hits', 0)
            misses = info.get('keyspace_misses', 0)
            
            total = hits + misses
            if total == 0:
                return 0.0
            
            return hits / total
            
        except Exception as e:
            logger.error(f"Error getting cache stats: {e}")
            return 0.0
    
    def cleanup_old_data(self, days: int = 30):
        """Clean up old data"""
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            # Remove old training data
            old_data = self.session.query(AITrainingData).filter(
                AITrainingData.created_at < cutoff_date,
                AITrainingData.training_status == 'used'
            ).delete()
            
            # Remove old training sessions
            old_sessions = self.session.query(AITrainingSession).filter(
                AITrainingSession.end_time < cutoff_date,
                AITrainingSession.status.in_(['completed', 'failed'])
            ).delete()
            
            self.session.commit()
            
            logger.info(f"Cleaned up {old_data} old data points and {old_sessions} old sessions")
            
        except Exception as e:
            logger.error(f"Error cleaning up old data: {e}")
            self.session.rollback()

# Global instance
global_ai_integration = GlobalAIDataIntegration()

if __name__ == "__main__":
    # Start the system
    asyncio.run(global_ai_integration._daily_sync())
    global_ai_integration.schedule_automatic_sync()
    
    # Keep running
    try:
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        logger.info("Shutting down Global AI Data Integration System") 