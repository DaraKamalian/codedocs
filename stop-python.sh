#!/bin/bash

echo "🛑 Stopping CodeRAG Python System..."

# Stop and remove containers
docker-compose -f docker-compose.python.yml down

echo ""
echo "✅ CodeRAG Python System stopped!"
echo ""
echo "💡 To start again: ./start-python.sh"
echo "🗑️  To remove all data: docker-compose -f docker-compose.python.yml down -v"
echo ""