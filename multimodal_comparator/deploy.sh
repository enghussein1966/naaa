#!/bin/bash

# Brain AI Models - Deployment Script
# ===================================

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_NAME="brain-ai-models"
DOCKER_REGISTRY="your-registry.com"
VERSION=$(git describe --tags --always --dirty)

# Functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

check_dependencies() {
    log_info "Checking dependencies..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed"
        exit 1
    fi
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose is not installed"
        exit 1
    fi
    
    # Check Git
    if ! command -v git &> /dev/null; then
        log_error "Git is not installed"
        exit 1
    fi
    
    log_success "All dependencies are installed"
}

build_images() {
    log_info "Building Docker images..."
    
    # Build backend image
    log_info "Building backend image..."
    docker build -t ${DOCKER_REGISTRY}/${PROJECT_NAME}-backend:${VERSION} ./backend
    docker tag ${DOCKER_REGISTRY}/${PROJECT_NAME}-backend:${VERSION} ${DOCKER_REGISTRY}/${PROJECT_NAME}-backend:latest
    
    # Build frontend image
    log_info "Building frontend image..."
    docker build -t ${DOCKER_REGISTRY}/${PROJECT_NAME}-frontend:${VERSION} ./frontend
    docker tag ${DOCKER_REGISTRY}/${PROJECT_NAME}-frontend:${VERSION} ${DOCKER_REGISTRY}/${PROJECT_NAME}-frontend:latest
    
    log_success "Images built successfully"
}

push_images() {
    log_info "Pushing images to registry..."
    
    # Push backend image
    docker push ${DOCKER_REGISTRY}/${PROJECT_NAME}-backend:${VERSION}
    docker push ${DOCKER_REGISTRY}/${PROJECT_NAME}-backend:latest
    
    # Push frontend image
    docker push ${DOCKER_REGISTRY}/${PROJECT_NAME}-frontend:${VERSION}
    docker push ${DOCKER_REGISTRY}/${PROJECT_NAME}-frontend:latest
    
    log_success "Images pushed successfully"
}

deploy_production() {
    log_info "Deploying to production..."
    
    # Create production environment file
    cat > .env.production << EOF
# Production Environment Configuration
NODE_ENV=production
DATABASE_TYPE=postgresql
DB_HOST=${DB_HOST}
DB_PORT=5432
DB_USERNAME=${DB_USERNAME}
DB_PASSWORD=${DB_PASSWORD}
DB_NAME=${DB_NAME}
REDIS_HOST=${REDIS_HOST}
REDIS_PORT=6379
SECRET_KEY=${SECRET_KEY}
TOKEN_EXPIRY_HOURS=24
FLASK_ENV=production
EOF
    
    # Deploy using docker-compose
    docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
    
    log_success "Production deployment completed"
}

deploy_staging() {
    log_info "Deploying to staging..."
    
    # Create staging environment file
    cat > .env.staging << EOF
# Staging Environment Configuration
NODE_ENV=staging
DATABASE_TYPE=postgresql
DB_HOST=${STAGING_DB_HOST}
DB_PORT=5432
DB_USERNAME=${STAGING_DB_USERNAME}
DB_PASSWORD=${STAGING_DB_PASSWORD}
DB_NAME=${STAGING_DB_NAME}
REDIS_HOST=${STAGING_REDIS_HOST}
REDIS_PORT=6379
SECRET_KEY=${STAGING_SECRET_KEY}
TOKEN_EXPIRY_HOURS=24
FLASK_ENV=staging
EOF
    
    # Deploy using docker-compose
    docker-compose -f docker-compose.yml -f docker-compose.staging.yml up -d
    
    log_success "Staging deployment completed"
}

run_tests() {
    log_info "Running tests..."
    
    # Run backend tests
    log_info "Running backend tests..."
    docker-compose run --rm backend pytest
    
    # Run frontend tests
    log_info "Running frontend tests..."
    docker-compose run --rm frontend npm test -- --watchAll=false
    
    log_success "All tests passed"
}

run_linting() {
    log_info "Running code linting..."
    
    # Lint backend code
    log_info "Linting backend code..."
    docker-compose run --rm backend black --check .
    docker-compose run --rm backend flake8 .
    docker-compose run --rm backend mypy .
    
    # Lint frontend code
    log_info "Linting frontend code..."
    docker-compose run --rm frontend npm run lint
    
    log_success "Linting completed successfully"
}

backup_database() {
    log_info "Creating database backup..."
    
    BACKUP_FILE="backup_$(date +%Y%m%d_%H%M%S).sql"
    
    docker-compose exec -T postgres pg_dump -U brain_ai_user brain_ai_db > backups/${BACKUP_FILE}
    
    log_success "Database backup created: backups/${BACKUP_FILE}"
}

restore_database() {
    if [ -z "$1" ]; then
        log_error "Please specify backup file to restore"
        exit 1
    fi
    
    log_info "Restoring database from $1..."
    
    docker-compose exec -T postgres psql -U brain_ai_user brain_ai_db < backups/$1
    
    log_success "Database restored successfully"
}

show_help() {
    echo "Brain AI Models - Deployment Script"
    echo "=================================="
    echo ""
    echo "Usage: $0 [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  build       - Build Docker images"
    echo "  push        - Push images to registry"
    echo "  deploy      - Deploy to production"
    echo "  staging     - Deploy to staging"
    echo "  test        - Run tests"
    echo "  lint        - Run code linting"
    echo "  backup      - Create database backup"
    echo "  restore     - Restore database from backup"
    echo "  stop        - Stop all services"
    echo "  logs        - Show service logs"
    echo "  status      - Show service status"
    echo "  help        - Show this help message"
    echo ""
    echo "Environment Variables:"
    echo "  DB_HOST, DB_USERNAME, DB_PASSWORD, DB_NAME"
    echo "  REDIS_HOST, SECRET_KEY"
    echo "  STAGING_DB_HOST, STAGING_DB_USERNAME, etc."
    echo ""
}

# Main script
case "$1" in
    build)
        check_dependencies
        build_images
        ;;
    push)
        check_dependencies
        push_images
        ;;
    deploy)
        check_dependencies
        build_images
        push_images
        deploy_production
        ;;
    staging)
        check_dependencies
        build_images
        push_images
        deploy_staging
        ;;
    test)
        check_dependencies
        run_tests
        ;;
    lint)
        check_dependencies
        run_linting
        ;;
    backup)
        backup_database
        ;;
    restore)
        restore_database $2
        ;;
    stop)
        docker-compose down
        log_success "Services stopped"
        ;;
    logs)
        docker-compose logs -f
        ;;
    status)
        docker-compose ps
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        log_error "Unknown command: $1"
        show_help
        exit 1
        ;;
esac 