#!/bin/bash

echo "🐍 Setting up CodeRAG Python System - Local Development"
echo ""

# Check Python version
python_version=$(python3 --version 2>/dev/null | cut -d' ' -f2)
if [ -z "$python_version" ]; then
    echo "❌ Python 3 is not installed. Please install Python 3.10+ first."
    exit 1
fi

echo "✅ Found Python $python_version"

# Check if we're in the right directory
if [ ! -f "requirements.txt" ]; then
    echo "❌ requirements.txt not found. Please run this script from the coderag directory."
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📚 Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from example..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANT: Edit .env file and add your OpenAI API key for natural language queries:"
    echo "   OPENAI_API_KEY=your_api_key_here"
    echo ""
fi

# Create necessary directories
mkdir -p logs exports frontend/static frontend/templates

# Check PHP installation
if command -v php >/dev/null 2>&1; then
    php_version=$(php --version | head -n1)
    echo "✅ Found PHP: $php_version"
else
    echo "⚠️  PHP not found. Please install PHP CLI to use the parser."
    echo "   On macOS: brew install php"
    echo "   On Ubuntu: sudo apt-get install php-cli"
fi

# Check if composer dependencies exist for PHP parser
if [ ! -d "vendor" ]; then
    if command -v composer >/dev/null 2>&1; then
        echo "📦 Installing PHP dependencies..."
        composer install
    else
        echo "⚠️  Composer not found. PHP parser dependencies not installed."
        echo "   Please install Composer and run: composer install"
    fi
fi

echo ""
echo "✅ Local setup complete!"
echo ""
echo "🚀 Next steps:"
echo "1. Start Neo4j locally (see instructions below)"
echo "2. Edit .env file with your OpenAI API key (optional)"
echo "3. Run: ./start-local.sh"
echo ""
echo "📊 Neo4j Setup Options:"
echo ""
echo "Option 1 - Neo4j Desktop (Recommended):"
echo "  • Download from: https://neo4j.com/download/"
echo "  • Create a new database with password 'coderag123'"
echo "  • Start the database"
echo ""
echo "Option 2 - Neo4j Docker (if you have Docker):"
echo "  • docker run -d --name neo4j-local -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/coderag123 neo4j:5.23-community"
echo ""
echo "Option 3 - Neo4j Server Installation:"
echo "  • Follow: https://neo4j.com/docs/operations-manual/current/installation/"
echo ""