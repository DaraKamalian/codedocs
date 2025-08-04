#!/bin/bash

echo "🐍 Starting CodeRAG Python System..."
echo ""

# Check if Docker is running
if ! docker info >/dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from example..."
    cp .env.example .env
    echo "⚠️  Please edit .env file and add your OpenAI API key for natural language queries"
fi

# Check if Python dependencies are installed
if [ ! -d "venv" ] && [ ! -f "requirements.txt" ]; then
    echo "📦 Installing Python dependencies..."
    pip install -r requirements.txt
fi

# Start the services using Python-specific compose file
echo "🐳 Starting Docker services..."
docker-compose -f docker-compose.python.yml up -d

echo ""
echo "⏳ Waiting for services to be ready..."

# Wait for Neo4j to be healthy
echo "   Waiting for Neo4j database..."
while ! docker-compose -f docker-compose.python.yml exec -T neo4j cypher-shell -u neo4j -p coderag123 "RETURN 1" >/dev/null 2>&1; do
    echo "   Still waiting for Neo4j..."
    sleep 2
done

echo "✅ Neo4j is ready!"

# Wait for Python application to be ready
echo "   Waiting for Python application..."
sleep 10

# Test the Python application
if curl -s http://localhost:8000/health >/dev/null 2>&1; then
    echo "✅ Python application is ready!"
else
    echo "⚠️  Python application might still be starting..."
fi

echo ""
echo "🎉 CodeRAG Python System is running!"
echo ""
echo "📊 Access points:"
echo "   • Python Web Interface:  http://localhost:8000"
echo "   • FastAPI Docs:          http://localhost:8000/docs"
echo "   • Neo4j Browser:         http://localhost:7474"
echo "   • Neo4j Credentials:     neo4j / coderag123"
echo ""
echo "🔧 Python CLI Usage:"
echo "   • Test connection:       python -m app.main health"
echo "   • Analyze codebase:      python -m app.main analyze /path/to/php/project"
echo "   • Interactive queries:   python -m app.main query \"Show all classes\""
echo "   • Start dev server:      python -m app.main serve --reload"
echo ""
echo "🚀 Example API calls:"
echo "   • Analyze:               curl -X POST http://localhost:8000/api/v1/analyze -H \"Content-Type: application/json\" -d '{\"codebase_path\": \"/path/to/php\"}'"
echo "   • Query:                 curl -X POST http://localhost:8000/api/v1/query -H \"Content-Type: application/json\" -d '{\"query\": \"Show all classes\"}'"
echo "   • Get stats:             curl http://localhost:8000/api/v1/stats"
echo ""
echo "🛑 To stop the system: ./stop-python.sh or docker-compose -f docker-compose.python.yml down"
echo ""