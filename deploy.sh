#!/bin/bash

# Mobile Cloud MCP Server Deployment Script

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_NAME="mobile-cloud-mcp-server"
VERSION="0.1.0"
DOCKER_REGISTRY=""
DOCKER_IMAGE=""
PYPI_REPOSITORY="https://pypi.org/simple"

# Functions
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

check_dependencies() {
    print_info "Checking dependencies..."
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        print_error "Python3 is not installed"
        exit 1
    fi
    
    # Check pip
    if ! command -v pip3 &> /dev/null; then
        print_error "pip3 is not installed"
        exit 1
    fi
    
    # Check Docker (optional)
    if command -v docker &> /dev/null; then
        DOCKER_AVAILABLE=true
    else
        DOCKER_AVAILABLE=false
        print_warning "Docker is not installed, skipping Docker operations"
    fi
    
    print_success "Dependencies checked"
}

setup_environment() {
    print_info "Setting up environment..."
    
    # Create virtual environment
    if [ ! -d ".venv" ]; then
        python3 -m venv .venv
        print_success "Virtual environment created"
    fi
    
    # Activate virtual environment
    source .venv/bin/activate
    
    # Upgrade pip
    pip install --upgrade pip
    
    # Install dependencies
    pip install -r requirements.txt
    
    # Install development dependencies if in development mode
    if [ "$1" == "dev" ]; then
        pip install -e ".[dev]"
    fi
    
    print_success "Environment setup completed"
}

run_tests() {
    print_info "Running tests..."
    
    if [ -d "tests" ]; then
        python -m pytest tests/ -v --cov=src --cov-report=term-missing
        if [ $? -eq 0 ]; then
            print_success "Tests passed"
        else
            print_error "Tests failed"
            exit 1
        fi
    else
        print_warning "No tests directory found, skipping tests"
    fi
}

run_linting() {
    print_info "Running linting..."
    
    # Check if development tools are installed
    if command -v black &> /dev/null && command -v isort &> /dev/null && command -v mypy &> /dev/null && command -v ruff &> /dev/null; then
        # Format code
        black src/
        isort src/
        
        # Run linting
        ruff check src/
        mypy src/
        
        print_success "Linting completed"
    else
        print_warning "Linting tools not installed, skipping linting"
        print_info "Install development dependencies: pip install -e '.[dev]'"
    fi
}

build_package() {
    print_info "Building package..."
    
    # Clean previous builds
    rm -rf build/ dist/ *.egg-info/
    
    # Build package
    python -m build
    
    if [ $? -eq 0 ]; then
        print_success "Package built successfully"
        
        # List built packages
        echo "Built packages:"
        ls -la dist/
    else
        print_error "Package build failed"
        exit 1
    fi
}

build_docker() {
    if [ "$DOCKER_AVAILABLE" = false ]; then
        print_warning "Docker not available, skipping Docker build"
        return
    fi
    
    print_info "Building Docker image..."
    
    # Set Docker image name
    if [ -n "$DOCKER_REGISTRY" ]; then
        DOCKER_IMAGE="$DOCKER_REGISTRY/$PROJECT_NAME:$VERSION"
    else
        DOCKER_IMAGE="$PROJECT_NAME:$VERSION"
    fi
    
    # Build Docker image
    docker build -t "$DOCKER_IMAGE" .
    
    if [ $? -eq 0 ]; then
        print_success "Docker image built: $DOCKER_IMAGE"
        
        # Tag as latest
        docker tag "$DOCKER_IMAGE" "${DOCKER_IMAGE%:*}:latest"
        print_success "Tagged as latest"
    else
        print_error "Docker build failed"
        exit 1
    fi
}

push_docker() {
    if [ "$DOCKER_AVAILABLE" = false ]; then
        print_warning "Docker not available, skipping Docker push"
        return
    fi
    
    if [ -z "$DOCKER_REGISTRY" ]; then
        print_warning "Docker registry not configured, skipping push"
        return
    fi
    
    print_info "Pushing Docker image to registry..."
    
    # Push to registry
    docker push "$DOCKER_IMAGE"
    docker push "${DOCKER_IMAGE%:*}:latest"
    
    if [ $? -eq 0 ]; then
        print_success "Docker image pushed to registry"
    else
        print_error "Docker push failed"
        exit 1
    fi
}

deploy_local() {
    print_info "Deploying locally..."
    
    # Check if server is already running
    if pgrep -f "mobile_cloud_mcp_server" > /dev/null; then
        print_warning "Server is already running, stopping it first"
        pkill -f "mobile_cloud_mcp_server"
        sleep 2
    fi
    
    # Start server in background
    nohup python -m mobile_cloud_mcp_server > server.log 2>&1 &
    SERVER_PID=$!
    
    # Wait for server to start
    sleep 3
    
    # Check if server is running
    if ps -p $SERVER_PID > /dev/null; then
        print_success "Server started with PID: $SERVER_PID"
        echo "Logs: server.log"
        echo "To stop server: kill $SERVER_PID"
    else
        print_error "Server failed to start"
        cat server.log
        exit 1
    fi
}

deploy_docker() {
    if [ "$DOCKER_AVAILABLE" = false ]; then
        print_error "Docker not available, cannot deploy with Docker"
        exit 1
    fi
    
    print_info "Deploying with Docker..."
    
    # Stop and remove existing container
    if docker ps -a --format '{{.Names}}' | grep -q "^$PROJECT_NAME$"; then
        print_info "Stopping existing container..."
        docker stop "$PROJECT_NAME" > /dev/null 2>&1
        docker rm "$PROJECT_NAME" > /dev/null 2>&1
    fi
    
    # Run new container
    docker run -d \
        --name "$PROJECT_NAME" \
        --restart unless-stopped \
        -p 8080:8080 \
        -e MOBILE_CLOUD_ACCESS_KEY_ID="$MOBILE_CLOUD_ACCESS_KEY_ID" \
        -e MOBILE_CLOUD_SECRET_ACCESS_KEY="$MOBILE_CLOUD_SECRET_ACCESS_KEY" \
        -e MOBILE_CLOUD_REGION="${MOBILE_CLOUD_REGION:-cn-north-1}" \
        -e MOBILE_CLOUD_ENDPOINT="${MOBILE_CLOUD_ENDPOINT:-https://ecs.10086.cn}" \
        -e LOG_LEVEL="${LOG_LEVEL:-INFO}" \
        "$PROJECT_NAME:$VERSION"
    
    if [ $? -eq 0 ]; then
        print_success "Container deployed successfully"
        echo "Container name: $PROJECT_NAME"
        echo "Port: 8080"
        echo "To view logs: docker logs -f $PROJECT_NAME"
        echo "To stop: docker stop $PROJECT_NAME"
    else
        print_error "Container deployment failed"
        exit 1
    fi
}

cleanup() {
    print_info "Cleaning up..."
    
    # Remove build artifacts
    rm -rf build/ dist/ *.egg-info/
    
    # Remove Python cache
    find . -type f -name "*.pyc" -delete
    find . -type d -name "__pycache__" -delete
    
    # Remove test artifacts
    rm -rf .coverage htmlcov/ .pytest_cache/
    
    print_success "Cleanup completed"
}

show_help() {
    echo "Mobile Cloud MCP Server Deployment Script"
    echo ""
    echo "Usage: $0 [command]"
    echo ""
    echo "Commands:"
    echo "  setup [dev]     Setup development environment (add 'dev' for dev dependencies)"
    echo "  test           Run tests"
    echo "  lint           Run linting and formatting"
    echo "  build          Build Python package"
    echo "  docker-build   Build Docker image"
    echo "  docker-push    Push Docker image to registry"
    echo "  deploy-local   Deploy locally"
    echo "  deploy-docker  Deploy with Docker"
    echo "  all            Run all steps (setup, test, lint, build, docker-build)"
    echo "  clean          Clean build artifacts"
    echo "  help           Show this help message"
    echo ""
    echo "Environment variables:"
    echo "  MOBILE_CLOUD_ACCESS_KEY_ID      Mobile Cloud access key ID"
    echo "  MOBILE_CLOUD_SECRET_ACCESS_KEY  Mobile Cloud secret access key"
    echo "  MOBILE_CLOUD_REGION             Region (default: cn-north-1)"
    echo "  MOBILE_CLOUD_ENDPOINT           API endpoint (default: https://ecs.10086.cn)"
    echo "  DOCKER_REGISTRY                 Docker registry URL"
    echo "  LOG_LEVEL                       Log level (default: INFO)"
    echo ""
}

# Main script
main() {
    COMMAND=${1:-"help"}
    
    case $COMMAND in
        "setup")
            check_dependencies
            setup_environment "$2"
            ;;
        "test")
            check_dependencies
            setup_environment
            run_tests
            ;;
        "lint")
            check_dependencies
            setup_environment "dev"
            run_linting
            ;;
        "build")
            check_dependencies
            setup_environment
            run_tests
            build_package
            ;;
        "docker-build")
            check_dependencies
            build_docker
            ;;
        "docker-push")
            check_dependencies
            push_docker
            ;;
        "deploy-local")
            check_dependencies
            setup_environment
            deploy_local
            ;;
        "deploy-docker")
            check_dependencies
            deploy_docker
            ;;
        "all")
            check_dependencies
            setup_environment "dev"
            run_tests
            run_linting
            build_package
            build_docker
            ;;
        "clean")
            cleanup
            ;;
        "help"|*)
            show_help
            ;;
    esac
}

# Run main function
main "$@"