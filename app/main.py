"""FastAPI main application."""

import asyncio
import time
from contextlib import asynccontextmanager
from pathlib import Path

import typer
import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse

from app.core.config import get_settings
from app.core.dependencies import cleanup_services, get_graph_service
from app.api.analysis import router as analysis_router
from app.api.queries import router as queries_router
from app.api.graph import router as graph_router


# Global variables for application state
app_start_time = time.time()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management."""
    # Startup
    print("🚀 Starting CodeRAG Python system...")
    
    # Initialize services
    try:
        graph_service = await get_graph_service()
        print("✅ Graph service initialized")
    except Exception as e:
        print(f"❌ Failed to initialize graph service: {e}")
        raise
    
    yield
    
    # Shutdown
    print("🛑 Shutting down CodeRAG system...")
    await cleanup_services()
    print("✅ Cleanup completed")


# Create FastAPI application
settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Python-powered PHP Codebase Knowledge Graph System with LangChain",
    lifespan=lifespan,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_hosts,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(analysis_router, prefix=settings.api_prefix, tags=["analysis"])
app.include_router(queries_router, prefix=settings.api_prefix, tags=["queries"])
app.include_router(graph_router, prefix=settings.api_prefix, tags=["graph"])

# Static files and templates (if web interface is enabled)
if settings.enable_web_interface:
    static_path = Path(settings.static_files_dir)
    templates_path = Path(settings.templates_dir)
    
    if static_path.exists():
        app.mount("/static", StaticFiles(directory=str(static_path)), name="static")
    
    if templates_path.exists():
        templates = Jinja2Templates(directory=str(templates_path))


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Root endpoint - serve web interface."""
    if settings.enable_web_interface and templates_path.exists():
        return templates.TemplateResponse("index.html", {"request": request})
    else:
        return {
            "message": "CodeRAG API",
            "version": settings.app_version,
            "docs": "/docs" if settings.debug else "disabled"
        }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        graph_service = await get_graph_service()
        neo4j_connected = await graph_service.test_connection()
        
        uptime = time.time() - app_start_time
        
        return {
            "status": "healthy" if neo4j_connected else "degraded",
            "version": settings.app_version,
            "neo4j_connected": neo4j_connected,
            "php_parser_available": True,  # TODO: Add actual check
            "openai_configured": bool(settings.openai_api_key),
            "uptime": uptime
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Health check failed: {str(e)}")


@app.get("/info")
async def app_info():
    """Application information."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "description": "Python-powered PHP Codebase Knowledge Graph System",
        "features": {
            "php_parsing": True,
            "knowledge_graph": True,
            "natural_language_queries": bool(settings.openai_api_key),
            "web_interface": settings.enable_web_interface,
            "real_time_updates": True
        },
        "endpoints": {
            "analysis": f"{settings.api_prefix}/analyze",
            "queries": f"{settings.api_prefix}/query",
            "graph": f"{settings.api_prefix}/graph",
            "health": "/health",
            "docs": "/docs" if settings.debug else None
        }
    }


# CLI interface using Typer
cli = typer.Typer(help="CodeRAG - Python-powered PHP Codebase Knowledge Graph System")


@cli.command()
def serve(
    host: str = typer.Option("127.0.0.1", help="Host to serve on"),
    port: int = typer.Option(8000, help="Port to serve on"),
    reload: bool = typer.Option(False, help="Enable auto-reload"),
    workers: int = typer.Option(1, help="Number of worker processes")
):
    """Start the FastAPI server."""
    print(f"🚀 Starting CodeRAG server on {host}:{port}")
    
    if reload and workers > 1:
        print("⚠️  Warning: --reload and --workers > 1 are not compatible. Using --workers=1")
        workers = 1
    
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=reload,
        workers=workers,
        log_level="info"
    )


@cli.command()
def analyze(
    codebase_path: str = typer.Argument(..., help="Path to PHP codebase"),
    clear: bool = typer.Option(False, "--clear", help="Clear existing graph data"),
    exclude: list[str] = typer.Option([], "--exclude", help="Patterns to exclude"),
    include_tests: bool = typer.Option(False, "--include-tests", help="Include test files"),
    max_file_size: int = typer.Option(10, "--max-file-size", help="Max file size in MB")
):
    """Analyze a PHP codebase via CLI."""
    async def run_analysis():
        try:
            # Initialize services
            from app.core.dependencies import get_analysis_service
            from app.models.api_models import AnalysisRequest
            
            analysis_service = await get_analysis_service()
            
            # Create analysis request
            request = AnalysisRequest(
                codebase_path=codebase_path,
                exclude_patterns=exclude or ["vendor", "node_modules", ".git", "cache", "tmp"],
                include_tests=include_tests,
                max_file_size_mb=max_file_size,
                clear_existing=clear
            )
            
            print(f"📁 Analyzing codebase: {codebase_path}")
            print(f"🚫 Excluding: {', '.join(request.exclude_patterns)}")
            
            # Run analysis
            result = await analysis_service.analyze_codebase(request)
            
            print(f"✅ Analysis completed in {result.processing_time:.2f}s")
            print(f"📊 Entities processed: {result.entities_processed}")
            print(f"🔗 Relationships processed: {result.relationships_processed}")
            print(f"📄 Files processed: {result.files_processed}")
            
            # Cleanup
            await cleanup_services()
            
        except Exception as e:
            print(f"❌ Analysis failed: {e}")
            raise typer.Exit(1)
    
    asyncio.run(run_analysis())


@cli.command()
def query(
    question: str = typer.Argument(..., help="Natural language query"),
    output_format: str = typer.Option("table", "--format", help="Output format (table, json)")
):
    """Query the knowledge graph via CLI."""
    async def run_query():
        try:
            from app.core.dependencies import get_graph_service
            
            graph_service = await get_graph_service()
            
            print(f"🔍 Executing query: {question}")
            
            # Execute query
            result = await graph_service.natural_language_query(question)
            
            if result.success:
                print(f"✅ Query completed in {result.execution_time:.2f}s")
                print(f"📊 Results: {result.count}")
                
                if result.cypher_query:
                    print(f"🔧 Generated Cypher: {result.cypher_query}")
                
                if output_format == "json":
                    import json
                    print(json.dumps(result.results, indent=2))
                else:
                    for i, res in enumerate(result.results[:10], 1):
                        print(f"{i}. {res}")
            else:
                print(f"❌ Query failed: {result.error_message}")
                if result.suggestions:
                    print("💡 Suggestions:")
                    for suggestion in result.suggestions:
                        print(f"  - {suggestion}")
            
            # Cleanup
            await cleanup_services()
            
        except Exception as e:
            print(f"❌ Query failed: {e}")
            raise typer.Exit(1)
    
    asyncio.run(run_query())


@cli.command()
def health():
    """Check system health."""
    async def check_health():
        try:
            from app.core.dependencies import get_analysis_service
            
            analysis_service = await get_analysis_service()
            health_result = await analysis_service.health_check()
            
            print(f"🏥 Overall Health: {'✅ Healthy' if health_result['overall_healthy'] else '❌ Unhealthy'}")
            
            for component, status in health_result['components'].items():
                status_icon = "✅" if status['healthy'] else "❌"
                print(f"   {component}: {status_icon}")
            
            # Cleanup
            await cleanup_services()
            
        except Exception as e:
            print(f"❌ Health check failed: {e}")
            raise typer.Exit(1)
    
    asyncio.run(check_health())


if __name__ == "__main__":
    cli()