#!/bin/bash

echo "🚀 Starting CodeRAG Python System - Local Development"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run ./setup-local.sh first."
    exit 1
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from example..."
    cp .env.example .env
fi

# Source environment variables
if [ -f ".env" ]; then
    echo "📋 Loading environment variables..."
    export $(cat .env | grep -v '^#' | xargs)
fi

# Test Neo4j connection
echo "🔍 Testing Neo4j connection..."
python3 -c "
import asyncio
from app.core.dependencies import get_graph_service

async def test_connection():
    try:
        graph_service = await get_graph_service()
        connected = await graph_service.test_connection()
        if connected:
            print('✅ Neo4j connection successful!')
        else:
            print('❌ Neo4j connection failed!')
            print('Please make sure Neo4j is running on bolt://127.0.0.1:7687')
            print('Username: neo4j, Password: coderag123')
            exit(1)
    except Exception as e:
        print(f'❌ Neo4j connection error: {e}')
        print('Please make sure Neo4j is running and configured correctly.')
        exit(1)

asyncio.run(test_connection())
" || exit 1

# Check system health
echo "🏥 Checking system health..."
python3 -m app.main health

# Start the development server
echo ""
echo "🌐 Starting FastAPI development server..."
echo ""
echo "📊 Access points will be:"
echo "   • Web Interface:         http://localhost:8000"
echo "   • API Documentation:     http://localhost:8000/docs"
echo "   • Interactive API Docs:  http://localhost:8000/redoc"
echo "   • Health Check:          http://localhost:8000/health"
echo ""
echo "💡 Press Ctrl+C to stop the server"
echo ""

# Start the server with reload for development
python3 -m app.main serve --host 127.0.0.1 --port 8000 --reload