# CodeRAG - PHP Codebase Knowledge Graph System

CodeRAG is a comprehensive system that captures entities and relationships in enterprise-sized PHP codebases, creates knowledge graphs, and enables natural language querying through an AI agent.

## Features

- **AST-based Code Analysis**: Uses nikic/PHP-Parser to extract classes, methods, functions, and relationships
- **Knowledge Graph Storage**: Stores code entities and relationships in Neo4j graph database
- **Natural Language Queries**: Query your codebase using natural language through an intelligent agent
- **CLI Interface**: Easy-to-use command-line interface for analysis and querying
- **Docker Support**: Complete Docker setup with Neo4j included
- **Batch Processing**: Handles large codebases efficiently with configurable batch processing
- **Incremental Updates**: Update the knowledge graph with only changed files
- **Rich Visualization**: Query results in multiple formats (table, JSON, Cypher)

## Architecture

The system consists of three main components:

1. **PHP Code Analyzer** (`src/Parser/PHPCodeAnalyzer.php`)
   - Parses PHP files using AST
   - Extracts entities: classes, interfaces, traits, methods, functions, properties
   - Identifies relationships: inheritance, implementation, composition, method calls

2. **Knowledge Graph Builder** (`src/Graph/`)
   - Stores entities and relationships in Neo4j
   - Batch processing for performance
   - Incremental updates support

3. **Query Agent** (`src/Agent/QueryAgent.php`)
   - Natural language query processing
   - Cypher query generation
   - Multiple output formats

## Installation

### Prerequisites

- PHP 8.1 or higher
- Composer
- Docker and Docker Compose (for Neo4j)

### Quick Start

1. **Clone and install dependencies:**
```bash
git clone <repository-url>
cd coderag
composer install
```

2. **Start Neo4j database:**
```bash
docker-compose up -d neo4j
```

3. **Test the installation:**
```bash
php bin/coderag test-connection
```

### Docker Installation

Run the complete system with Docker:

```bash
docker-compose up -d
docker-compose exec coderag-app php bin/coderag interactive
```

## Usage

### Command Line Interface

The main interface is through the `bin/coderag` command:

```bash
# Analyze a PHP codebase
php bin/coderag analyze /path/to/your/php/project

# Query the knowledge graph
php bin/coderag query "Show classes that extend BaseController"

# Interactive mode
php bin/coderag interactive

# View statistics
php bin/coderag stats
```

### CLI Usage

**📁 Recursive Directory Scanning**: The system automatically scans the target directory and **all subdirectories** recursively for PHP files.

```bash
# Analyze a codebase (recursively scans all subdirectories)
php bin/coderag /path/to/project

# Clear existing data and reanalyze with verbose output
php bin/coderag /path/to/project --clear --verbose

# Include test directories (excluded by default)
php bin/coderag /path/to/project --include-tests

# Custom exclusion patterns
php bin/coderag /path/to/project --exclude=vendor --exclude=cache --exclude=build

# Limit file size (default: 10MB)
php bin/coderag /path/to/project --max-file-size=20

# Run queries
php bin/coderag --action=query --query="Show all classes"
php bin/coderag --action=query --query="Find classes that extend Controller"

# View statistics
php bin/coderag --action=stats

# Interactive mode
php bin/coderag --action=interactive

# Test connection
php bin/coderag --action=test-connection
```

**🚫 Default Exclusions**: vendor/, node_modules/, .git/, cache/, tmp/, tests/ (use `--include-tests` to include test directories)

### Query Examples

Natural language queries:
- "Show classes that extend BaseController"
- "Find classes with name User"
- "Show methods in class UserService"
- "What classes implement UserInterface"
- "Show dependencies of OrderProcessor"
- "Find all classes"

Direct Cypher queries:
```cypher
MATCH (c:Class)-[:EXTENDS]->(parent:Class {name: 'BaseController'})
RETURN c.name, c.namespace
```

### Configuration

Configuration is managed through `config/config.yaml`:

```yaml
# Neo4j connection
neo4j:
  uri: bolt://localhost:7687
  username: neo4j
  password: coderag123

# Parser settings
parser:
  batch_size: 1000
  exclude_patterns:
    - "*/vendor/*"
    - "*/tests/*"

# Agent settings
agent:
  max_results: 100
  enable_fuzzy_search: true
```

Environment variables override config file settings:
- `NEO4J_URI`
- `NEO4J_USERNAME` 
- `NEO4J_PASSWORD`
- `CODERAG_BATCH_SIZE`

## Examples

### Analyzing a Laravel Project

```bash
# Analyze Laravel codebase
php bin/coderag analyze /path/to/laravel/project --clear

# Find all controllers
php bin/coderag query "find controllers"

# Show User model dependencies
php bin/coderag query "show dependencies of User"

# Find classes in App namespace
php bin/coderag query "find classes in App namespace"
```

### Analyzing a Symfony Project

```bash
# Analyze Symfony codebase
php bin/coderag analyze /path/to/symfony/project

# Find all services
php bin/coderag query "find classes with Service in name"

# Show class hierarchy
php bin/coderag query "show classes that extend AbstractController"
```

## Knowledge Graph Schema

### Node Types

- **Class**: PHP classes with properties like name, namespace, abstract, final
- **Interface**: PHP interfaces
- **Trait**: PHP traits
- **Method**: Class methods with visibility, parameters, return types
- **Function**: Global functions
- **Property**: Class properties with visibility and types
- **File**: Source code files
- **Namespace**: PHP namespaces

### Relationship Types

- **EXTENDS**: Class inheritance
- **IMPLEMENTS**: Interface implementation
- **USES**: Trait usage
- **CONTAINS**: Class contains method/property
- **CALLS**: Method calls (when detectable)
- **DEPENDS_ON**: Class dependencies

## Query Patterns

### Common Cypher Patterns

```cypher
-- Find all classes in a namespace
MATCH (c:Class) WHERE c.namespace =~ '.*App\\\\Models.*' RETURN c

-- Class hierarchy
MATCH path = (c:Class {name: 'User'})-[:EXTENDS*0..]->(parent)
RETURN path

-- Method complexity
MATCH (c:Class)-[:CONTAINS]->(m:Method)
RETURN c.name, count(m) as method_count
ORDER BY method_count DESC

-- Interface implementations
MATCH (i:Interface)<-[:IMPLEMENTS]-(c:Class)
RETURN i.name, collect(c.name) as implementations
```

## Development

### Project Structure

```
coderag/
├── src/
│   ├── Parser/          # AST parsing and analysis
│   ├── Graph/           # Neo4j integration
│   ├── Agent/           # Query processing
│   ├── CLI/             # Command line interface
│   └── Config/          # Configuration management
├── config/              # Configuration files
├── bin/                 # Executable scripts
├── docker/              # Docker configuration
└── tests/               # Unit tests
```

### Running Tests

```bash
composer test
```

### Code Quality

```bash
# Static analysis
composer analyse

# Code style check
composer cs-check

# Fix code style
composer cs-fix
```

## Troubleshooting

### Common Issues

1. **Neo4j connection failed**
   - Ensure Neo4j is running: `docker-compose ps`
   - Check credentials in config or environment variables
   - Verify ports are not blocked

2. **Parse errors**
   - Check PHP version compatibility
   - Exclude problematic files with exclude_patterns
   - Use verbose mode to see which files fail

3. **Memory issues with large codebases**
   - Reduce batch_size in configuration
   - Increase PHP memory limit
   - Process in smaller chunks

4. **Query timeouts**
   - Create database indexes: set `create_indexes: true`
   - Reduce max_results
   - Optimize Cypher queries

### Performance Tuning

- Adjust `batch_size` based on available memory
- Use `exclude_patterns` to skip unnecessary files
- Enable database indexes for better query performance
- Consider processing large codebases in multiple runs

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Related Projects

- [nikic/PHP-Parser](https://github.com/nikic/PHP-Parser) - PHP AST parser
- [Neo4j](https://neo4j.com/) - Graph database
- [LangChain](https://python.langchain.com/) - LLM framework (future integration)

## Support

For issues and questions:
1. Check the troubleshooting section
2. Search existing issues
3. Create a new issue with detailed information