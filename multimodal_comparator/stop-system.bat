@echo off
echo ========================================
echo Medical AI System Stop Script
echo ========================================

echo Stopping Docker containers...
docker-compose -f docker-compose-xampp.yml down

echo Stopping Redis container...
docker stop medical-ai-redis 2>nul
docker rm medical-ai-redis 2>nul

echo System stopped successfully!
pause
