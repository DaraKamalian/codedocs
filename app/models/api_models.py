"""Pydantic models for API requests and responses."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, validator
from enum import Enum


class AnalysisRequest(BaseModel):
    """Request model for codebase analysis."""
    codebase_path: str = Field(..., description="Path to the codebase directory")
    exclude_patterns: List[str] = Field(
        default=["vendor", "node_modules", ".git", "cache", "tmp", "tests"],
        description="Patterns to exclude from analysis"
    )
    include_tests: bool = Field(default=False, description="Whether to include test files")
    max_file_size_mb: int = Field(default=10, description="Maximum file size to process in MB")
    clear_existing: bool = Field(default=False, description="Clear existing graph data")
    batch_size: int = Field(default=1000, description="Batch size for processing")

    @validator('codebase_path')
    def validate_codebase_path(cls, v):
        if not v or not v.strip():
            raise ValueError('Codebase path cannot be empty')
        return v.strip()

    @validator('batch_size')
    def validate_batch_size(cls, v):
        if v <= 0:
            raise ValueError('Batch size must be positive')
        return v


class QueryRequest(BaseModel):
    """Request model for natural language queries."""
    query: str = Field(..., description="Natural language query")
    limit: Optional[int] = Field(None, description="Maximum number of results")
    include_cypher: bool = Field(default=False, description="Include generated Cypher in response")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context for the query")

    @validator('query')
    def validate_query(cls, v):
        if not v or not v.strip():
            raise ValueError('Query cannot be empty')
        return v.strip()


class CypherQueryRequest(BaseModel):
    """Request model for direct Cypher queries."""
    cypher: str = Field(..., description="Cypher query string")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Query parameters")
    limit: Optional[int] = Field(None, description="Maximum number of results")

    @validator('cypher')
    def validate_cypher(cls, v):
        if not v or not v.strip():
            raise ValueError('Cypher query cannot be empty')
        return v.strip()


class OutputFormat(str, Enum):
    """Supported output formats."""
    JSON = "json"
    TABLE = "table"
    GRAPH = "graph"
    CSV = "csv"


class AnalysisResponse(BaseModel):
    """Response model for analysis operations."""
    success: bool = Field(..., description="Whether the analysis was successful")
    message: str = Field(..., description="Status message")
    data: Optional[Dict[str, Any]] = Field(None, description="Analysis results")
    processing_time: float = Field(..., description="Processing time in seconds")
    errors: List[str] = Field(default_factory=list, description="Any errors encountered")


class QueryResponse(BaseModel):
    """Response model for query operations."""
    success: bool = Field(..., description="Whether the query was successful")
    query: str = Field(..., description="Original query")
    cypher_query: Optional[str] = Field(None, description="Generated Cypher query")
    results: List[Dict[str, Any]] = Field(default_factory=list, description="Query results")
    count: int = Field(..., description="Number of results")
    execution_time: float = Field(..., description="Execution time in seconds")
    explanation: Optional[str] = Field(None, description="Query explanation")
    suggestions: List[str] = Field(default_factory=list, description="Alternative query suggestions")
    error: Optional[str] = Field(None, description="Error message if query failed")


class GraphVisualizationRequest(BaseModel):
    """Request model for graph visualization."""
    node_types: Optional[List[str]] = Field(None, description="Node types to include")
    relationship_types: Optional[List[str]] = Field(None, description="Relationship types to include")
    max_nodes: int = Field(default=500, description="Maximum number of nodes to return")
    layout: str = Field(default="force", description="Layout algorithm")
    filters: Optional[Dict[str, Any]] = Field(None, description="Additional filters")


class GraphVisualizationResponse(BaseModel):
    """Response model for graph visualization."""
    nodes: List[Dict[str, Any]] = Field(..., description="Graph nodes for visualization")
    edges: List[Dict[str, Any]] = Field(..., description="Graph edges for visualization")
    statistics: Dict[str, Any] = Field(..., description="Graph statistics")
    layout_info: Dict[str, Any] = Field(default_factory=dict, description="Layout information")


class FileUploadRequest(BaseModel):
    """Request model for file upload analysis."""
    file_name: str = Field(..., description="Name of the uploaded file")
    file_size: int = Field(..., description="Size of the uploaded file")
    content_type: str = Field(..., description="MIME type of the file")
    analysis_options: Optional[AnalysisRequest] = Field(None, description="Analysis options")


class StatsResponse(BaseModel):
    """Response model for graph statistics."""
    total_nodes: int = Field(..., description="Total number of nodes")
    total_relationships: int = Field(..., description="Total number of relationships")
    node_counts: Dict[str, int] = Field(..., description="Count by node type")
    relationship_counts: Dict[str, int] = Field(..., description="Count by relationship type")
    complexity_metrics: Dict[str, Any] = Field(default_factory=dict, description="Code complexity metrics")
    last_updated: Optional[str] = Field(None, description="Last update timestamp")


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str = Field(..., description="Health status")
    version: str = Field(..., description="Application version")
    neo4j_connected: bool = Field(..., description="Neo4j connection status")
    php_parser_available: bool = Field(..., description="PHP parser availability")
    openai_configured: bool = Field(..., description="OpenAI configuration status")
    uptime: float = Field(..., description="Application uptime in seconds")


class ErrorResponse(BaseModel):
    """Response model for errors."""
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
    timestamp: str = Field(..., description="Error timestamp")


class WebSocketMessage(BaseModel):
    """Model for WebSocket messages."""
    type: str = Field(..., description="Message type")
    data: Dict[str, Any] = Field(..., description="Message data")
    timestamp: str = Field(..., description="Message timestamp")


class ProgressUpdate(BaseModel):
    """Model for progress updates."""
    operation: str = Field(..., description="Operation name")
    current: int = Field(..., description="Current progress")
    total: int = Field(..., description="Total items")
    percentage: float = Field(..., description="Progress percentage")
    message: str = Field(..., description="Progress message")
    eta: Optional[float] = Field(None, description="Estimated time to completion")