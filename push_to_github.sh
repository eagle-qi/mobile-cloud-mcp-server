#!/bin/bash

# Push Mobile Cloud MCP Server to GitHub

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_NAME="mobile-cloud-mcp-server"
GITHUB_USERNAME="oraclehpux"
GITHUB_REPO="$PROJECT_NAME"
GITHUB_URL="https://github.com/$GITHUB_USERNAME/$GITHUB_REPO.git"
BRANCH="main"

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

check_git() {
    print_info "Checking Git installation..."
    
    if ! command -v git &> /dev/null; then
        print_error "Git is not installed"
        exit 1
    fi
    
    print_success "Git is installed"
}

check_git_config() {
    print_info "Checking Git configuration..."
    
    # Check user name
    if ! git config --get user.name &> /dev/null; then
        print_warning "Git user.name is not set"
        echo "Please set your Git user name:"
        echo "  git config --global user.name \"Your Name\""
        exit 1
    fi
    
    # Check user email
    if ! git config --get user.email &> /dev/null; then
        print_warning "Git user.email is not set"
        echo "Please set your Git user email:"
        echo "  git config --global user.email \"your.email@example.com\""
        exit 1
    fi
    
    print_success "Git configuration is valid"
}

check_github_access() {
    print_info "Checking GitHub access..."
    
    # Try to access GitHub API
    if curl -s "https://api.github.com/users/$GITHUB_USERNAME" | grep -q '"message": "Not Found"'; then
        print_error "GitHub user '$GITHUB_USERNAME' not found"
        echo "Please update GITHUB_USERNAME in this script"
        exit 1
    fi
    
    print_success "GitHub access verified"
}

initialize_git_repo() {
    print_info "Initializing Git repository..."
    
    # Check if already a git repository
    if [ -d ".git" ]; then
        print_warning "Already a Git repository, skipping initialization"
        return
    fi
    
    # Initialize git repository
    git init
    
    # Create .gitignore if not exists
    if [ ! -f ".gitignore" ]; then
        cat > .gitignore << EOF
# Byte-compiled / optimized / DLL files
__pycache__/
*.py[cod]
*$py.class

# Distribution / packaging
build/
dist/
*.egg-info/

# Virtual environments
.venv/
venv/
env/

# IDE files
.vscode/
.idea/
*.swp
*.swo

# Logs
*.log
logs/

# Environment variables
.env
*.local

# Test coverage
.coverage
htmlcov/
.pytest_cache/
EOF
        print_success ".gitignore created"
    fi
    
    # Add all files
    git add .
    
    # Initial commit
    git commit -m "Initial commit: Mobile Cloud MCP Server v0.1.0"
    
    print_success "Git repository initialized"
}

create_github_repo() {
    print_info "Creating GitHub repository..."
    
    # Check if repository already exists
    if curl -s "https://api.github.com/repos/$GITHUB_USERNAME/$GITHUB_REPO" | grep -q '"message": "Not Found"'; then
        print_info "Creating new repository: $GITHUB_REPO"
        
        # Create repository using GitHub API
        # Note: This requires a GitHub personal access token
        if [ -z "$GITHUB_TOKEN" ]; then
            print_warning "GITHUB_TOKEN not set, cannot create repository via API"
            echo "Please create the repository manually:"
            echo "  https://github.com/new"
            echo "  Repository name: $GITHUB_REPO"
            echo "  Description: Mobile Cloud MCP Server for China Mobile Cloud"
            echo "  Public repository"
            echo ""
            read -p "Press Enter after creating the repository..."
        else
            # Create repository using API
            curl -X POST \
                -H "Authorization: token $GITHUB_TOKEN" \
                -H "Accept: application/vnd.github.v3+json" \
                "https://api.github.com/user/repos" \
                -d "{\"name\":\"$GITHUB_REPO\",\"description\":\"Mobile Cloud MCP Server for China Mobile Cloud\",\"private\":false}"
            
            if [ $? -eq 0 ]; then
                print_success "GitHub repository created"
            else
                print_error "Failed to create GitHub repository"
                exit 1
            fi
        fi
    else
        print_success "GitHub repository already exists"
    fi
}

add_github_remote() {
    print_info "Adding GitHub remote..."
    
    # Check if remote already exists
    if git remote | grep -q "origin"; then
        print_warning "Remote 'origin' already exists"
        echo "Current remote URL:"
        git remote get-url origin
        echo ""
        read -p "Do you want to update it? (y/n): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            git remote set-url origin "$GITHUB_URL"
            print_success "Remote URL updated"
        else
            print_info "Keeping existing remote"
        fi
    else
        git remote add origin "$GITHUB_URL"
        print_success "GitHub remote added"
    fi
}

push_to_github() {
    print_info "Pushing to GitHub..."
    
    # Push to GitHub
    if git push -u origin "$BRANCH"; then
        print_success "Successfully pushed to GitHub"
        echo ""
        echo "Repository URL: $GITHUB_URL"
        echo "Branch: $BRANCH"
    else
        print_error "Failed to push to GitHub"
        
        # Try with force if user agrees
        read -p "Do you want to force push? (y/n): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            if git push -u origin "$BRANCH" --force; then
                print_success "Successfully force pushed to GitHub"
            else
                print_error "Force push also failed"
                exit 1
            fi
        else
            exit 1
        fi
    fi
}

setup_github_actions() {
    print_info "Setting up GitHub Actions..."
    
    # Create GitHub Actions directory
    mkdir -p .github/workflows
    
    # Create CI workflow
    cat > .github/workflows/ci.yml << 'EOF'
name: CI

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.8", "3.9", "3.10", "3.11", "3.12"]

    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python ${{ matrix.python-version }}
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pytest pytest-asyncio pytest-cov
    
    - name: Run tests
      run: |
        python -m pytest tests/ -v --cov=src --cov-report=term-missing
    
    - name: Upload coverage to Codecov
      uses: codecov/codecov-action@v3
      with:
        file: ./coverage.xml
        fail_ci_if_error: false

  lint:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with: python-version: "3.12"
    
    - name: Install linting tools
      run: |
        python -m pip install --upgrade pip
        pip install black isort mypy ruff
    
    - name: Check formatting with black
      run: black --check src/
    
    - name: Check imports with isort
      run: isort --check-only src/
    
    - name: Check types with mypy
      run: mypy src/
    
    - name: Check with ruff
      run: ruff check src/

  build:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with: python-version: "3.12"
    
    - name: Install build tools
      run: |
        python -m pip install --upgrade pip
        pip install build
    
    - name: Build package
      run: python -m build
    
    - name: Upload artifacts
      uses: actions/upload-artifact@v3
      with:
        name: dist
        path: dist/
EOF
    
    print_success "GitHub Actions workflow created"
    
    # Create release workflow
    cat > .github/workflows/release.yml << 'EOF'
name: Release

on:
  push:
    tags:
      - 'v*'

jobs:
  build-and-publish:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with: python-version: "3.12"
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install build twine
    
    - name: Build package
      run: python -m build
    
    - name: Publish to PyPI
      env:
        TWINE_USERNAME: __token__
        TWINE_PASSWORD: ${{ secrets.PYPI_TOKEN }}
      run: twine upload dist/*
    
    - name: Create GitHub Release
      uses: softprops/action-gh-release@v1
      with:
        files: dist/*
        generate_release_notes: true
EOF
    
    print_success "Release workflow created"
    
    # Add workflows to git
    git add .github/
    git commit -m "Add GitHub Actions workflows" || true
}

create_readme() {
    print_info "Creating README..."
    
    # Check if README already exists
    if [ -f "README.md" ]; then
        print_success "README.md already exists"
        return
    fi
    
    # Create comprehensive README
    cat > README.md << 'EOF'
# Mobile Cloud MCP Server

A Model Context Protocol (MCP) server for managing China Mobile Cloud resources.

## Features

- **Compute Service**: Manage ECS instances (create, start, stop, reboot, delete)
- **Network Service**: Manage VPCs, subnets, security groups, elastic IPs
- **Storage Service**: Manage cloud volumes and object storage
- **Load Balancer**: Manage load balancers and listeners
- **Monitoring**: Get metrics and set alarms
- **Billing**: View costs and set budget alerts

## Quick Start

### Installation

```bash
# Install from PyPI
pip install mobile-cloud-mcp-server

# Or install from source
git clone https://github.com/your-username/mobile-cloud-mcp-server.git
cd mobile-cloud-mcp-server
pip install -e .
```

### Configuration

Create a `.env` file:

```bash
MOBILE_CLOUD_ACCESS_KEY_ID=your_access_key_id
MOBILE_CLOUD_SECRET_ACCESS_KEY=your_secret_access_key
MOBILE_CLOUD_REGION=cn-north-1
MOBILE_CLOUD_ENDPOINT=https://ecs.10086.cn
```

### Running the Server

```bash
# Run directly
mobile-cloud-mcp-server

# Or using Python module
python -m mobile_cloud_mcp_server
```

## Usage with MCP Clients

### With Claude Desktop

Add to your Claude Desktop configuration (`~/Library/Application Support/Claude/claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "mobile-cloud": {
      "command": "mobile-cloud-mcp-server"
    }
  }
}
```

### With Cursor

Add to your Cursor configuration:

```json
{
  "mcpServers": {
    "mobile-cloud": {
      "command": "mobile-cloud-mcp-server"
    }
  }
}
```

## Available Tools

The server provides the following MCP tools:

### Compute Tools
- `list_instances` - List ECS instances
- `create_instance` - Create new ECS instance
- `start_instance` - Start an instance
- `stop_instance` - Stop an instance
- `reboot_instance` - Reboot an instance
- `delete_instance` - Delete an instance
- `get_instance_details` - Get instance details
- `list_instance_types` - List available instance types
- `list_images` - List available images

### Network Tools
- `list_vpcs` - List VPCs
- `list_subnets` - List subnets
- `list_security_groups` - List security groups
- `list_elastic_ips` - List elastic IPs
- `allocate_elastic_ip` - Allocate new elastic IP
- `bind_elastic_ip` - Bind elastic IP to instance
- `unbind_elastic_ip` - Unbind elastic IP
- `release_elastic_ip` - Release elastic IP
- `create_security_group` - Create security group
- `add_security_group_rule` - Add rule to security group
- `create_vpc` - Create VPC
- `create_subnet` - Create subnet

### Storage Tools
- `list_volumes` - List cloud volumes
- `create_volume` - Create new volume
- `attach_volume` - Attach volume to instance
- `detach_volume` - Detach volume
- `delete_volume` - Delete volume
- `list_buckets` - List object storage buckets
- `list_objects` - List objects in bucket
- `create_bucket` - Create bucket
- `delete_bucket` - Delete bucket
- `upload_object` - Upload object
- `download_object` - Download object
- `delete_object` - Delete object
- `get_volume_snapshots` - List volume snapshots
- `create_volume_snapshot` - Create volume snapshot

### Load Balancer Tools
- `list_load_balancers` - List load balancers
- `list_listeners` - List listeners
- `create_load_balancer` - Create load balancer
- `delete_load_balancer` - Delete load balancer
- `create_listener` - Create listener
- `delete_listener` - Delete listener
- `add_backend_server` - Add backend server
- `remove_backend_server` - Remove backend server
- `get_load_balancer_health` - Get load balancer health
- `modify_load_balancer_bandwidth` - Modify bandwidth

### Monitoring Tools
- `get_monitoring_metrics` - Get monitoring metrics
- `list_alarms` - List alarm rules
- `create_alarm` - Create alarm rule
- `delete_alarm` - Delete alarm rule
- `get_alarm_history` - Get alarm history
- `list_available_metrics` - List available metrics
- `get_resource_status` - Get resource status
- `set_alarm_state` - Set alarm state

### Billing Tools
- `get_billing_overview` - Get billing overview
- `get_resource_cost` - Get resource cost
- `list_billing_items` - List billing items
- `get_cost_by_service` - Get cost by service
- `get_daily_cost_trend` - Get daily cost trend
- `get_cost_forecast` - Get cost forecast
- `set_budget_alert` - Set budget alert
- `get_budget_status` - Get budget status

## Development

### Project Structure

```
mobile-cloud-mcp-server/
├── src/mobile_cloud_mcp_server/
│   ├── __init__.py
│   ├── __main__.py
│   ├── config.py          # Configuration management
│   ├── client.py          # Mobile Cloud API client
│   ├── server.py          # MCP server implementation
│   └── tools/             # MCP tools
│       ├── __init__.py
│       ├── compute_tools.py
│       ├── network_tools.py
│       ├── storage_tools.py
│       ├── loadbalancer_tools.py
│       ├── monitoring_tools.py
│       └── billing_tools.py
├── tests/                 # Test files
├── .github/workflows/     # GitHub Actions
├── pyproject.toml        # Project configuration
├── requirements.txt      # Dependencies
├── Dockerfile           # Docker configuration
├── docker-compose.yml   # Docker Compose
├── Makefile            # Development commands
└── README.md           # This file
```

### Running Tests

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=src --cov-report=term-missing
```

### Code Quality

```bash
# Format code
black src/
isort src/

# Lint code
ruff check src/
mypy src/
```

## Deployment

### Docker

```bash
# Build Docker image
docker build -t mobile-cloud-mcp-server .

# Run Docker container
docker run -d \
  --name mobile-cloud-mcp-server \
  -p 8080:8080 \
  -e MOBILE_CLOUD_ACCESS_KEY_ID=your_key \
  -e MOBILE_CLOUD_SECRET_ACCESS_KEY=your_secret \
  mobile-cloud-mcp-server
```

### Docker Compose

```bash
# Create .env file
echo "MOBILE_CLOUD_ACCESS_KEY_ID=your_key" > .env
echo "MOBILE_CLOUD_SECRET_ACCESS_KEY=your_secret" >> .env

# Start services
docker-compose up -d
```

## License

Apache License 2.0

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Support

- Issues: https://github.com/your-username/mobile-cloud-mcp-server/issues
- Discussions: https://github.com/your-username/mobile-cloud-mcp-server/discussions

## Acknowledgements

- Inspired by [Alibaba Cloud Ops MCP Server](https://github.com/aliyun/alibaba-cloud-ops-mcp-server)
- Built with [Model Context Protocol](https://spec.modelcontextprotocol.io/)
- Uses [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
EOF
    
    print_success "README.md created"
}

show_summary() {
    print_success "========================================"
    print_success "  Mobile Cloud MCP Server Setup Complete"
    print_success "========================================"
    echo ""
    echo "What was done:"
    echo "1. ✅ Git repository initialized"
    echo "2. ✅ GitHub repository configured"
    echo "3. ✅ Code pushed to GitHub"
    echo "4. ✅ GitHub Actions workflows created"
    echo "5. ✅ README.md created"
    echo ""
    echo "Next steps:"
    echo "1. Update GITHUB_USERNAME in push_to_github.sh"
    echo "2. Add your Mobile Cloud credentials to .env file"
    echo "3. Test the server locally: make run"
    echo "4. Configure secrets in GitHub repository:"
    echo "   - PYPI_TOKEN for Python package publishing"
    echo "   - CODECOV_TOKEN for code coverage"
    echo ""
    echo "Repository URL: $GITHUB_URL"
    echo ""
}

# Main script
main() {
    print_info "Starting GitHub push process for $PROJECT_NAME"
    echo ""
    
    # Check prerequisites
    check_git
    check_git_config
    check_github_access
    
    # Initialize local repository
    initialize_git_repo
    
    # Create README if not exists
    create_readme
    
    # Create GitHub repository
    create_github_repo
    
    # Add GitHub remote
    add_github_remote
    
    # Setup GitHub Actions
    setup_github_actions
    
    # Push to GitHub
    push_to_github
    
    # Show summary
    show_summary
}

# Check if running with correct parameters
if [ "$1" == "--help" ] || [ "$1" == "-h" ]; then
    echo "Usage: $0"
    echo ""
    echo "This script pushes the Mobile Cloud MCP Server to GitHub."
    echo ""
    echo "Environment variables:"
    echo "  GITHUB_USERNAME    Your GitHub username (default: your-username)"
    echo "  GITHUB_TOKEN       GitHub personal access token (optional)"
    echo ""
    echo "Before running:"
    echo "1. Update GITHUB_USERNAME in this script"
    echo "2. Create a GitHub personal access token with repo scope"
    echo "3. Set GITHUB_TOKEN environment variable (optional)"
    exit 0
fi

# Run main function
main