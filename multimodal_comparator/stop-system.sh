#!/bin/bash

echo "========================================"
echo "Medical AI System Stop Script"
echo "========================================"

echo "Stopping Docker containers..."
docker-compose -f docker-compose-xampp.yml down

echo "Stopping Redis container..."
docker stop medical-ai-redis 2>/dev/null
docker rm medical-ai-redis 2>/dev/null

echo "System stopped successfully!"
