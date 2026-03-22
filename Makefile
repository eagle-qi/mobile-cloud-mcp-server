# Mobile Cloud MCP Server Makefile

.PHONY: help install dev-install test lint format clean build run docker-build docker-run docker-push

help:
	@echo "Mobile Cloud MCP Server"
	@echo ""
	@echo "Available commands:"
	@echo "  install        Install production dependencies"
	@echo "  dev-install    Install development dependencies"
	@echo "  test          Run tests"
	@echo "  lint          Run linting checks"
	@echo "  format        Format code"
	@echo "  clean         Clean build artifacts"
	@echo "  build         Build package"
	@echo "  run           Run server locally"
	@echo "  docker-build  Build Docker image"
	@echo "  docker-run    Run Docker container"
	@echo "  docker-push   Push Docker image to registry"

install:
	pip install -r requirements.txt

dev-install:
	pip install -r requirements.txt
	pip install -e ".[dev]"

test:
	pytest tests/ -v --cov=src --cov-report=term-missing --cov-report=html

lint:
	ruff check src/
	mypy src/
	black --check src/
	isort --check-only src/

format:
	black src/
	isort src/
	ruff check --fix src/

clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .coverage
	rm -rf htmlcov/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete

build:
	python -m build

run:
	@echo "Running Mobile Cloud MCP Server..."
	@echo "Make sure to set environment variables:"
	@echo "  export MOBILE_CLOUD_ACCESS_KEY_ID=your_key_id"
	@echo "  export MOBILE_CLOUD_SECRET_ACCESS_KEY=your_secret_key"
	@echo ""
	python -m mobile_cloud_mcp_server

docker-build:
	docker build -t mobile-cloud-mcp-server:latest .

docker-run:
	@echo "Running Docker container..."
	@echo "Make sure to set environment variables in .env file"
	docker-compose up -d

docker-push:
	@echo "Specify registry: make docker-push REGISTRY=your-registry"
	@if [ -z "$(REGISTRY)" ]; then \
		echo "Error: REGISTRY variable is required"; \
		exit 1; \
	fi
	docker tag mobile-cloud-mcp-server:latest $(REGISTRY)/mobile-cloud-mcp-server:latest
	docker push $(REGISTRY)/mobile-cloud-mcp-server:latest

# Development helpers
watch:
	@echo "Watching for changes..."
	@echo "Press Ctrl+C to stop"
	@while true; do \
		find src/ -name "*.py" -type f | entr -d make run; \
		sleep 1; \
	done

docs:
	@echo "Generating documentation..."
	@echo "TODO: Add documentation generation"

check: lint test
	@echo "All checks passed!"