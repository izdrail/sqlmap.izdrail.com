#!/bin/bash

#
# SQLMap FastAPI Setup Script
# Initializes and validates project configuration
#

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_NAME="SQLMap FastAPI"
REQUIRED_FILES=("Makefile" "docker-compose.yml" "Dockerfile" "main.py" "requirements.txt")
REQUIRED_COMMANDS=("docker" "docker-compose" "python3" "curl" "make")

# Functions
print_header() {
    echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║${NC}  $1"
    echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_info() {
    echo -e "${BLUE}ℹ${NC} $1"
}

check_command() {
    if command -v "$1" &> /dev/null; then
        print_success "$1 found"
        return 0
    else
        print_error "$1 not found"
        return 1
    fi
}

check_file() {
    if [ -f "$1" ]; then
        print_success "$1 exists"
        return 0
    else
        print_error "$1 missing"
        return 1
    fi
}

check_docker() {
    print_info "Checking Docker setup..."
    
    if ! docker --version &> /dev/null; then
        print_error "Docker not installed"
        return 1
    fi
    print_success "Docker is installed"
    
    if ! docker-compose --version &> /dev/null; then
        print_error "Docker Compose not installed"
        return 1
    fi
    print_success "Docker Compose is installed"
    
    if ! docker ps &> /dev/null; then
        print_error "Docker daemon not running"
        return 1
    fi
    print_success "Docker daemon is running"
    
    return 0
}

validate_python() {
    print_info "Checking Python setup..."
    
    if ! python3 --version &> /dev/null; then
        print_error "Python 3 not found"
        return 1
    fi
    
    local python_version=$(python3 --version | awk '{print $2}')
    print_success "Python $python_version found"
    
    return 0
}

validate_files() {
    print_info "Checking project files..."
    
    local missing=0
    for file in "${REQUIRED_FILES[@]}"; do
        if ! check_file "$file"; then
            missing=$((missing + 1))
        fi
    done
    
    return $missing
}

create_env_file() {
    if [ -f ".env" ]; then
        print_warning ".env already exists"
        return 0
    fi
    
    print_info "Creating .env file..."
    
    cat > .env << 'EOF'
# SQLMap FastAPI Environment Configuration

# Docker Image Configuration
IMAGE_NAME=sqlmap.izdrail.com
IMAGE_TAG=latest

# Service Configuration
SERVICE_NAME=sqlmap-api
CONTAINER_NAME=sqlmap-api

# API Configuration
API_URL=http://localhost:8000
API_PORT=8000

# Python Configuration
PYTHONUNBUFFERED=1

# Logging
LOG_LEVEL=INFO

# Deployment
ENVIRONMENT=development
EOF

    print_success ".env file created"
}

create_directories() {
    print_info "Creating necessary directories..."
    
    mkdir -p output logs
    chmod 755 output logs
    
    print_success "Directories created"
}

validate_docker_compose() {
    print_info "Validating docker-compose.yml..."
    
    if docker-compose config > /dev/null 2>&1; then
        print_success "docker-compose.yml is valid"
        return 0
    else
        print_error "docker-compose.yml is invalid"
        return 1
    fi
}

test_make() {
    print_info "Testing make..."
    
    if make help > /dev/null 2>&1; then
        print_success "make is working"
        return 0
    else
        print_error "make is not working"
        return 1
    fi
}

show_summary() {
    echo ""
    print_header "Setup Summary"
    echo ""
    echo "Project: $PROJECT_NAME"
    echo "Image:   sqlmap.izdrail.com"
    echo "API URL: http://localhost:8000"
    echo ""
    echo -e "${YELLOW}Next steps:${NC}"
    echo "  1. Review .env file"
    echo "  2. Run: make build"
    echo "  3. Run: make up"
    echo "  4. Run: make health"
    echo "  5. Open: http://localhost:8000/docs"
    echo ""
    echo -e "${YELLOW}Useful commands:${NC}"
    echo "  make help       - Show all available commands"
    echo "  make all        - Complete setup"
    echo "  make test       - Run tests"
    echo "  make docs       - Open API docs"
    echo "  make logs       - View logs"
    echo ""
}

main() {
    print_header "SQLMap FastAPI Project Setup"
    echo ""
    
    # Check required commands
    print_info "Checking required commands..."
    local cmd_missing=0
    for cmd in "${REQUIRED_COMMANDS[@]}"; do
        if ! check_command "$cmd"; then
            cmd_missing=$((cmd_missing + 1))
        fi
    done
    echo ""
    
    if [ $cmd_missing -gt 0 ]; then
        print_error "Missing $cmd_missing required command(s)"
        echo ""
        print_warning "Please install missing commands and try again"
        exit 1
    fi
    
    # Validate project files
    if ! validate_files; then
        echo ""
        print_error "Project files validation failed"
        exit 1
    fi
    echo ""
    
    # Check Docker
    if ! check_docker; then
        echo ""
        print_error "Docker setup validation failed"
        exit 1
    fi
    echo ""
    
    # Validate Python
    if ! validate_python; then
        echo ""
        print_error "Python setup validation failed"
        exit 1
    fi
    echo ""
    
    # Validate docker-compose.yml
    if ! validate_docker_compose; then
        echo ""
        print_error "docker-compose.yml validation failed"
        exit 1
    fi
    echo ""
    
    # Test make
    if ! test_make; then
        echo ""
        print_warning "make test returned non-zero (this may be normal)"
    fi
    echo ""
    
    # Create environment files
    create_env_file
    create_directories
    echo ""
    
    # Show summary
    show_summary
    
    print_success "Setup validation complete!"
    exit 0
}

# Run main function
main "$@"