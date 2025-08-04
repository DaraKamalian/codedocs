#!/bin/bash

# CodeRAG Local Query Helper Script

if [ $# -eq 0 ]; then
    echo "🧠 CodeRAG Local Query Tool"
    echo ""
    echo "Usage: $0 \"<your natural language query>\""
    echo ""
    echo "Example Queries:"
    echo "  $0 \"Show all classes\""
    echo "  $0 \"Find classes that extend Controller\""
    echo "  $0 \"What methods are in the User class?\""
    echo "  $0 \"Show classes implementing UserInterface\""
    echo "  $0 \"Find the most complex classes\""
    echo "  $0 \"What traits are used in the codebase?\""
    echo ""
    echo "Advanced Queries:"
    echo "  $0 \"Show class hierarchy for User\""
    echo "  $0 \"Find all controller classes\""
    echo "  $0 \"What classes have the most methods?\""
    echo "  $0 \"Show dependencies of OrderService\""
    echo ""
    echo "💡 Tip: Use quotes around your query to handle spaces and special characters"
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

echo "🧠 Processing your query..."
echo "📝 Query: $1"
echo ""

# Run the query
python3 -m app.main query "$1"

echo ""
echo "💡 Tips:"
echo "   • Try different phrasings if you don't get expected results"
echo "   • Use specific class/method names when possible"
echo "   • Check the web interface for visual results: http://localhost:8000"
echo ""