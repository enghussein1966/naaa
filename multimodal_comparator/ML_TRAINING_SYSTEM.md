# ML Training System

This document provides an overview of the ML Training System, including setup instructions, architecture, and usage guidelines.

## Table of Contents
- [Overview](#overview)
- [System Architecture](#system-architecture)
- [Prerequisites](#prerequisites)
- [Setup and Installation](#setup-and-installation)
- [Configuration](#configuration)
- [Running the System](#running-the-system)
- [API Documentation](#api-documentation)
- [Troubleshooting](#troubleshooting)
- [License](#license)

## Overview

The ML Training System is a comprehensive solution for training, versioning, and deploying machine learning models. It consists of:

- **Frontend**: React-based user interface for managing training jobs and model versions
- **Backend**: Laravel API for request handling and business logic
- **ML Service**: FastAPI service for model training and inference
- **Database**: MySQL for storing training metadata and model versions
- **Cache/Queue**: Redis for job queuing and caching
- **Monitoring**: Prometheus and Grafana for system monitoring

## System Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│                 │     │                 │     │                 │
│  React          │────▶│  Laravel        │────▶│  MySQL          │
│  Frontend       │     │  Backend        │     │  Database       │
│                 │     │                 │     │                 │
└────────┬────────┘     └────────┬────────┘     └─────────────────┘
         │                       │
         │                       │
         ▼                       ▼
┌─────────────────┐     ┌─────────────────┐
│                 │     │                 │
│  User           │     │  FastAPI        │     ┌─────────────────┐
│  Browser        │     │  ML Service     │────▶│  Model Storage  │
│                 │     │                 │     │  (S3/Local)     │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                                │
                                │
                        ┌───────┴───────┐
                        │               │
                        ▼               ▼
                ┌─────────────┐ ┌─────────────┐
                │             │ │             │
                │  Redis      │ │  Prometheus │
                │  (Queue)    │ │  + Grafana  │
                │             │ │             │
                └─────────────┘ └─────────────┘
```

## Prerequisites

- Docker and Docker Compose
- Node.js (v16+)
- PHP (v8.1+)
- Composer
- Python (v3.8+)
- MySQL (v8.0+)
- Redis

## Setup and Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd <project-directory>
```

### 2. Backend Setup

```bash
cd my-app/my-app-backend

# Install PHP dependencies
composer install

# Copy environment file
cp .env.example .env

# Generate application key
php artisan key:generate

# Run database migrations
php artisan migrate

# Install frontend dependencies
npm install

# Build frontend assets
npm run build
```

### 3. ML Service Setup

```bash
cd medfusionnet

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
```

### 4. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Copy environment file
cp .env.example .env.local
```

## Configuration

### Backend (Laravel)

Update `.env` file in `my-app/my-app-backend`:

```env
APP_ENV=local
APP_DEBUG=true
APP_URL=http://localhost:8000

DB_CONNECTION=mysql
DB_HOST=db
DB_PORT=3306
DB_DATABASE=laravel
DB_USERNAME=root
DB_PASSWORD=secret

REDIS_HOST=redis
REDIS_PASSWORD=null
REDIS_PORT=6379

ML_SERVICE_URL=http://ml-service:8000
```

### ML Service (FastAPI)

Update `.env` file in `medfusionnet`:

```env
# Database
DB_HOST=db
DB_NAME=laravel
DB_USER=root
DB_PASS=secret

# Training
TRAINING_DIR=./data/training
MODEL_DIR=./models

# Redis
REDIS_HOST=redis
REDIS_PORT=6379

# Logging
LOG_LEVEL=INFO
```

### Frontend (React)

Update `.env.local` file in `frontend`:

```env
REACT_APP_API_URL=http://localhost:8000/api
REACT_APP_WS_URL=ws://localhost:6001
```

## Running the System

### Development Mode

1. Start the backend services:

```bash
cd my-app/my-app-backend
php artisan serve
```

2. Start the frontend development server:

```bash
cd frontend
npm start
```

3. Start the ML service:

```bash
cd medfusionnet
uvicorn app.main:app --reload
```

### Production Mode with Docker

```bash
# Build and start all services
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## API Documentation

### Training Jobs

- `GET /api/training/jobs` - List all training jobs
- `GET /api/training/jobs/{id}` - Get a specific training job
- `POST /api/training/jobs` - Create a new training job
- `POST /api/training/jobs/{id}/cancel` - Cancel a running training job

### Model Versions

- `GET /api/models` - List all model versions
- `GET /api/models/{id}` - Get a specific model version
- `POST /api/models` - Create a new model version
- `PUT /api/models/{id}` - Update a model version
- `DELETE /api/models/{id}` - Delete a model version
- `POST /api/models/{id}/deploy` - Deploy a model version

## Troubleshooting

### Common Issues

1. **Database Connection Issues**
   - Verify database credentials in `.env`
   - Ensure MySQL service is running
   - Run `php artisan migrate` to create required tables

2. **ML Service Not Starting**
   - Check Python version (requires 3.8+)
   - Verify all dependencies are installed
   - Check service logs for errors

3. **Frontend Not Connecting to Backend**
   - Verify `REACT_APP_API_URL` in frontend `.env.local`
   - Check CORS configuration in Laravel backend
   - Ensure backend service is running

### Viewing Logs

```bash
# Laravel logs
cd my-app/my-app-backend/storage/logs

# ML service logs
cd medfusionnet/logs

# Docker container logs
docker-compose logs -f
```

## License

This project is licensed under the [MIT License](LICENSE).

---

For additional support, please contact [Your Support Email] or open an issue in the repository.
