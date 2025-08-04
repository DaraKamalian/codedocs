#!/bin/bash

# CodeRAG Local Analysis Helper Script

if [ $# -eq 0 ]; then
    echo "🔍 CodeRAG Local Analysis Tool"
    echo ""
    echo "Usage: $0 <php_codebase_path> [options]"
    echo ""
    echo "Examples:"
    echo "  $0 /path/to/php/project"
    echo "  $0 /path/to/project --clear --include-tests"
    echo "  $0 ~/code/laravel-app --exclude vendor --exclude node_modules"
    echo ""
    echo "Options:"
    echo "  --clear              Clear existing graph data"
    echo "  --include-tests      Include test files in analysis"
    echo "  --exclude <pattern>  Exclude directories (can be used multiple times)"
    echo "  --max-file-size <mb> Maximum file size to process (default: 10MB)"
    echo "  --verbose           Verbose output"
    echo ""
    echo "Popular PHP Projects to Test:"
    echo "  • Laravel:    git clone https://github.com/laravel/laravel.git"
    echo "  • Symfony:    git clone https://github.com/symfony/symfony.git"
    echo "  • WordPress:  git clone https://github.com/WordPress/WordPress.git"
    echo ""
    exit 1
fi

# Check if virtual environment is activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo "🔧 Activating virtual environment..."
    if [ -f "venv/bin/activate" ]; then
        source venv/bin/activate
    else
        echo "❌ Virtual environment not found. Please run ./setup-local.sh first."
        exit 1
    fi
fi

# Source environment variables
if [ -f ".env" ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

echo "🔍 Starting PHP Codebase Analysis..."
echo ""

# Run the analysis
python3 -m app.main analyze "$@"

echo ""
echo "✅ Analysis complete!"
echo ""
echo "🌐 View results at:"
echo "   • Web Interface: http://localhost:8000"
echo "   • Or run queries: ./run-query.sh \"Show all classes\""
echo ""