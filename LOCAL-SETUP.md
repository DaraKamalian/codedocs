# CodeRAG v2.0 - Local Development Setup

🚀 **No Docker Required - Pure Local Development**

This guide will help you set up and run CodeRAG Python system locally without Docker.

## 🎯 Quick Start (3 Steps)

### **Step 1: Setup**
```bash
./setup-local.sh
```

### **Step 2: Start Neo4j**
You need Neo4j running locally. Choose one option:

**Option A - Neo4j Desktop (Easiest)**
1. Download from: https://neo4j.com/download/
2. Install and create a new database
3. Set password to: `coderag123`
4. Start the database

**Option B - Neo4j with Docker (if you have Docker)**
```bash
docker run -d --name neo4j-local \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/coderag123 \
  neo4j:5.23-community
```

### **Step 3: Start CodeRAG**
```bash
./start-local.sh
```

🎉 **Done!** Visit http://localhost:8000

## 📖 Detailed Setup Guide

### **Prerequisites**
- **Python 3.10+** (check with `python3 --version`)
- **PHP CLI** (check with `php --version`)
- **Composer** (check with `composer --version`) 
- **Neo4j Database** (running locally)

### **Installation Steps**

**1. Clone and Navigate**
```bash
git clone <repository-url>
cd coderag
```

**2. Run Setup Script**
```bash
./setup-local.sh
```
This will:
- Create Python virtual environment
- Install Python dependencies
- Create `.env` file
- Install PHP dependencies
- Create necessary directories

**3. Configure Environment**
Edit `.env` file and add your OpenAI API key (optional but recommended):
```bash
OPENAI_API_KEY=your_api_key_here
```

**4. Start Neo4j**
Choose your preferred method from Step 2 above.

**5. Start CodeRAG**
```bash
./start-local.sh
```

## 🎮 Usage Examples

### **Analyze a PHP Codebase**
```bash
# Basic analysis
./run-analysis.sh /path/to/php/project

# Clear existing data and analyze
./run-analysis.sh /path/to/project --clear

# Include test files
./run-analysis.sh /path/to/project --include-tests

# Exclude specific directories
./run-analysis.sh /path/to/project --exclude vendor --exclude cache
```

### **Query Your Codebase**
```bash
# Natural language queries
./run-query.sh "Show all classes"
./run-query.sh "Find classes that extend Controller"
./run-query.sh "What methods are in the User class?"
./run-query.sh "Show the most complex classes"
```

### **Development Server**
```bash
# Start with auto-reload for development
./dev-server.sh
```

## 🧪 Test with Sample Projects

### **Laravel Framework**
```bash
# Clone Laravel
git clone https://github.com/laravel/laravel.git /tmp/laravel-test
cd /tmp/laravel-test
composer install

# Analyze with CodeRAG
cd /path/to/coderag
./run-analysis.sh /tmp/laravel-test --clear

# Query the Laravel codebase
./run-query.sh "Show all controller classes"
./run-query.sh "Find classes that extend Illuminate\Http\Request"
```

### **Symfony Framework**
```bash
# Clone Symfony
git clone https://github.com/symfony/symfony.git /tmp/symfony-test

# Analyze with CodeRAG
./run-analysis.sh /tmp/symfony-test --clear

# Query Symfony codebase
./run-query.sh "Show classes implementing ContainerInterface"
./run-query.sh "Find all console command classes"
```

## 🌐 Web Interface

Once running, access these URLs:

- **Main Interface**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Interactive API Docs**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health
- **Neo4j Browser**: http://localhost:7474 (if using Neo4j Desktop/Docker)

## 🔧 CLI Commands

### **Direct Python Commands**
```bash
# Activate virtual environment first
source venv/bin/activate

# Health check
python -m app.main health

# Analyze codebase
python -m app.main analyze /path/to/php/project --clear

# Natural language query
python -m app.main query "Show all classes"

# Start server
python -m app.main serve --reload
```

### **API Examples**
```bash
# Analyze codebase via API
curl -X POST http://localhost:8000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{"codebase_path": "/path/to/php/project", "clear_existing": true}'

# Natural language query via API
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Show all classes that extend Controller"}'

# Get graph statistics
curl http://localhost:8000/api/v1/stats
```

## 🛠️ Development Workflow

### **Typical Development Session**
```bash
# 1. Start development server
./dev-server.sh

# 2. In another terminal, analyze a codebase
./run-analysis.sh /path/to/php/project --clear

# 3. Test queries
./run-query.sh "Show all classes"

# 4. Check web interface
# Visit http://localhost:8000

# 5. View API docs
# Visit http://localhost:8000/docs
```

### **Code Changes**
The development server auto-reloads when you change Python code:
- Edit files in `app/`
- Server automatically restarts
- Refresh your browser to see changes

## 🔍 Troubleshooting

### **Common Issues**

**1. Virtual Environment Not Found**
```bash
# Solution: Run setup script
./setup-local.sh
```

**2. Neo4j Connection Failed**
```bash
# Check Neo4j is running
# Neo4j Desktop: Check if database is started
# Docker: docker ps (should see neo4j container)

# Test connection manually
python -c "
import asyncio
from app.core.dependencies import get_graph_service
async def test():
    service = await get_graph_service()
    print(await service.test_connection())
asyncio.run(test())
"
```

**3. PHP Parser Not Working**
```bash
# Check PHP installation
php --version

# Check Composer dependencies
composer install

# Test PHP parser directly
php php_parser/parser.php --info
```

**4. Import Errors**
```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

**5. OpenAI API Not Working**
```bash
# Add API key to .env file
echo "OPENAI_API_KEY=your_api_key_here" >> .env

# Restart the server
./start-local.sh
```

### **Environment Variables**
Key environment variables in `.env`:
```bash
# Required for Neo4j
NEO4J_URI=neo4j://127.0.0.1:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=coderag123

# Optional for natural language queries
OPENAI_API_KEY=your_api_key_here

# Development settings
DEBUG=true
LOG_LEVEL=INFO
```

## 📊 Performance Tips

### **For Large Codebases**
```bash
# Reduce batch size for memory constraints
export DEFAULT_BATCH_SIZE=500

# Exclude large directories
./run-analysis.sh /path/to/project --exclude vendor --exclude node_modules --exclude cache

# Limit file size
./run-analysis.sh /path/to/project --max-file-size 5
```

### **Neo4j Optimization**
```bash
# If using Neo4j Desktop, allocate more memory:
# Settings > Memory > Heap Size: 2GB
# Settings > Memory > Page Cache: 1GB
```

## 🔄 Updating

### **Update Python Dependencies**
```bash
source venv/bin/activate
pip install --upgrade -r requirements.txt
```

### **Update PHP Dependencies**
```bash
composer update
```

### **Reset Everything**
```bash
# Remove virtual environment
rm -rf venv

# Remove environment file
rm .env

# Run setup again
./setup-local.sh
```

## 📚 Next Steps

1. **Analyze your first PHP project**
2. **Try natural language queries**
3. **Explore the web interface**
4. **Check out the API documentation**
5. **Set up your OpenAI API key for advanced queries**

## 💡 Tips

- Use the helper scripts (`./run-analysis.sh`, `./run-query.sh`) for easier CLI usage
- The web interface at http://localhost:8000 provides a great visual experience
- Check http://localhost:8000/docs for complete API documentation
- Use `./dev-server.sh` for development with auto-reload
- Natural language queries work best with an OpenAI API key

**Happy coding with CodeRAG! 🚀**