#!/bin/bash

# CodeRAG Development Server - Auto-reload enabled

echo "🔥 Starting CodeRAG Development Server with Auto-reload"
echo ""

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

# Set debug mode
export DEBUG=true
export LOG_LEVEL=DEBUG

echo "🌐 Server will start at: http://localhost:8000"
echo "📚 API Docs available at: http://localhost:8000/docs"
echo "🔄 Auto-reload enabled - changes will restart the server"
echo ""
echo "💡 Press Ctrl+C to stop the server"
echo ""

# Start the development server with reload
python3 -m app.main serve --host 127.0.0.1 --port 8000 --reload