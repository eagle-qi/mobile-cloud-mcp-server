#!/bin/bash

# Simple push script for Mobile Cloud MCP Server

echo "🚀 Starting GitHub push process..."

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo "❌ Git is not installed"
    exit 1
fi

echo "✅ Git is installed"

# Check git config
if ! git config --get user.name &> /dev/null; then
    echo "❌ Git user.name is not set"
    echo "Please set your Git user name:"
    echo "  git config --global user.name \"Your Name\""
    exit 1
fi

if ! git config --get user.email &> /dev/null; then
    echo "❌ Git user.email is not set"
    echo "Please set your Git user email:"
    echo "  git config --global user.email \"your.email@example.com\""
    exit 1
fi

echo "✅ Git configuration is valid"

# Initialize git repository if not already
if [ ! -d ".git" ]; then
    echo "📁 Initializing Git repository..."
    git init
    git add .
    git commit -m "Initial commit: Mobile Cloud MCP Server v0.1.0"
    echo "✅ Git repository initialized"
fi

# Ask for GitHub username
read -p "Enter your GitHub username: " GITHUB_USERNAME
read -p "Enter repository name (default: mobile-cloud-mcp-server): " REPO_NAME
REPO_NAME=${REPO_NAME:-mobile-cloud-mcp-server}

GITHUB_URL="https://github.com/$GITHUB_USERNAME/$REPO_NAME.git"

echo ""
echo "📋 Configuration:"
echo "  GitHub Username: $GITHUB_USERNAME"
echo "  Repository Name: $REPO_NAME"
echo "  Repository URL: $GITHUB_URL"
echo ""

# Add remote
echo "🔗 Adding GitHub remote..."
git remote remove origin 2>/dev/null || true
git remote add origin "$GITHUB_URL"

# Create GitHub repository (manual step)
echo "📝 Please create a new repository on GitHub:"
echo "   URL: https://github.com/new"
echo "   Repository name: $REPO_NAME"
echo "   Description: Mobile Cloud MCP Server for China Mobile Cloud"
echo "   Public repository"
echo "   Do NOT initialize with README, .gitignore, or license"
echo ""
read -p "Press Enter after creating the repository on GitHub..."

# Push to GitHub
echo "📤 Pushing to GitHub..."
if git push -u origin main 2>/dev/null || git push -u origin master 2>/dev/null; then
    echo "✅ Successfully pushed to GitHub"
    echo ""
    echo "🎉 Repository published successfully!"
    echo "📊 URL: https://github.com/$GITHUB_USERNAME/$REPO_NAME"
    echo ""
    echo "Next steps:"
    echo "1. Add your Mobile Cloud credentials to .env file"
    echo "2. Test the server locally: make run"
    echo "3. Configure GitHub Actions secrets if needed"
else
    echo "❌ Failed to push to GitHub"
    echo ""
    echo "Trying to create main branch..."
    git branch -M main
    if git push -u origin main; then
        echo "✅ Successfully pushed to GitHub (main branch)"
        echo "📊 URL: https://github.com/$GITHUB_USERNAME/$REPO_NAME"
    else
        echo "❌ Still failed. Please check your GitHub credentials and repository."
        echo "You may need to create a personal access token:"
        echo "  https://github.com/settings/tokens"
    fi
fi