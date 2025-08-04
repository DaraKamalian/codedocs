# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

CodeRAG is a knowledge graph system that analyzes PHP codebases and creates queryable graph representations using Neo4j. The project has been rewritten from PHP to Python (v2.0) while preserving the original PHP parser functionality. It uses FastAPI, LangChain, and Neo4j to enable natural language querying of code relationships.

## Architecture

### Hybrid Language Architecture
- **Python Backend** (`app/`): FastAPI application with async processing, LangChain integration, and REST API
- **PHP Parser** (`php_parser/`): Preserved original nikic/PHP-Parser for AST analysis 
- **Communication**: Python subprocess interface calls PHP parser via JSON exchange

### Core Components
- **FastAPI Application** (`app/main.py`): Main server with CLI interface using Typer
- **Graph Service** (`app/services/graph_service.py`): Neo4j operations with LangChain GraphCypherQAChain
- **Analysis Service** (`app/services/analysis_service.py`): Orchestrates PHP parsing and graph storage
- **Parser Interface** (`app/core/parser_interface.py`): Python-PHP subprocess bridge
- **Configuration** (`app/core/config.py`): Pydantic settings with environment variable support

### Data Flow
1. Python receives analysis request
2. Calls PHP parser via subprocess with JSON options
3. PHP parser uses nikic/PHP-Parser to extract AST entities
4. Python stores entities/relationships in Neo4j
5. LangChain enables natural language queries over graph

## Development Commands

### Setup and Environment
```bash
# Initial setup (creates virtual environment, installs dependencies)
./setup-local.sh

# Start system (checks Neo4j, starts FastAPI server)
./start-local.sh

# Development server with auto-reload
./dev-server.sh
```

### Analysis and Querying
```bash
# Analyze PHP codebase
./run-analysis.sh /path/to/php/project --clear
./run-analysis.sh /path/to/project --exclude vendor --exclude cache

# Natural language queries
./run-query.sh "Show all classes that extend Controller"
./run-query.sh "Find methods in UserService class"

# Direct Python commands (requires venv activation)
python -m app.main analyze /path/to/project --clear
python -m app.main query "Show all classes"
python -m app.main health
```

### PHP Parser Dependencies (Minimal)
```bash
# Install only essential parser dependencies
php composer.phar install --no-dev

# Test parser functionality  
php php_parser/parser.php --info
```

## Key Configuration

### Environment Variables (.env)
```bash
# Neo4j Connection (required)
NEO4J_URI=neo4j://127.0.0.1:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=coderag123

# OpenAI for Natural Language Queries (optional)
OPENAI_API_KEY=your_api_key_here

# PHP Parser Settings
PHP_EXECUTABLE=php
PHP_PARSER_SCRIPT=php_parser/parser.php
DEFAULT_BATCH_SIZE=1000
```

### Analysis Configuration
- **Default Exclusions**: vendor/, node_modules/, .git/, cache/, tmp/, tests/
- **File Size Limit**: 10MB default
- **Batch Processing**: 1000 entities per batch
- **Recursive Scanning**: All subdirectories included automatically

## Testing and Quality

### Python System
```bash
# Run with virtual environment activated
source venv/bin/activate
pytest tests/                    # Run Python tests (if they exist)
python -m app.main health        # System health check
```

### PHP Parser System  
```bash
# Minimal setup - only parser dependencies installed
php composer.phar install --no-dev
```

## APOC Dependency Management

The system gracefully handles Neo4j configurations without APOC procedures:
- **With APOC**: Full LangChain natural language query support
- **Without APOC**: Basic graph operations work, limited natural language queries
- **Fallback**: System continues operation with warnings when APOC unavailable

## Graph Schema

### Node Types
- **Class**: PHP classes with namespace, visibility, abstract/final flags
- **Interface**: PHP interfaces  
- **Trait**: PHP traits
- **Method**: Class methods with parameters, return types, visibility
- **Function**: Global functions
- **Property**: Class properties
- **File**: Source files with paths
- **Namespace**: PHP namespace hierarchy

### Relationship Types
- **EXTENDS**: Class inheritance
- **IMPLEMENTS**: Interface implementation  
- **USES**: Trait usage
- **CONTAINS**: Class contains method/property
- **CALLS**: Method invocations (when detectable)
- **DEPENDS_ON**: Class dependencies

## Common Troubleshooting

### Dependency Issues
- Run `./setup-local.sh` to reset virtual environment
- LangChain version compatibility managed in requirements.txt

### Neo4j Connection
- Ensure Neo4j running on localhost:7687 with password `coderag123`
- Test with `python -m app.main health`

### PHP Parser Issues  
- Verify PHP CLI available and composer dependencies installed
- Test directly: `php php_parser/parser.php --info`

## API Endpoints

When server running on localhost:8000:
- **Web Interface**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Analysis**: POST /api/v1/analyze
- **Query**: POST /api/v1/query  
- **Statistics**: GET /api/v1/stats
- **Health**: GET /health