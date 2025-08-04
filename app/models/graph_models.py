"""Pydantic models for graph data structures."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from enum import Enum


class NodeType(str, Enum):
    """Supported node types in the knowledge graph."""
    CLASS = "class"
    INTERFACE = "interface"
    TRAIT = "trait"
    METHOD = "method"
    FUNCTION = "function"
    PROPERTY = "property"
    FILE = "file"
    NAMESPACE = "namespace"


class RelationshipType(str, Enum):
    """Supported relationship types in the knowledge graph."""
    EXTENDS = "EXTENDS"
    IMPLEMENTS = "IMPLEMENTS"
    USES = "USES"
    CONTAINS = "CONTAINS"
    CALLS = "CALLS"
    DEPENDS_ON = "DEPENDS_ON"
    INSTANTIATES = "INSTANTIATES"


class GraphNode(BaseModel):
    """Represents a node in the knowledge graph."""
    id: str = Field(..., description="Unique identifier for the node")
    type: NodeType = Field(..., description="Type of the node")
    name: str = Field(..., description="Name of the entity")
    namespace: Optional[str] = Field(None, description="Namespace of the entity")
    file_path: Optional[str] = Field(None, description="Source file path")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")

    class Config:
        use_enum_values = True


class GraphRelationship(BaseModel):
    """Represents a relationship in the knowledge graph."""
    from_node: str = Field(..., description="Source node ID")
    to_node: str = Field(..., description="Target node ID")
    type: RelationshipType = Field(..., description="Type of relationship")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")

    class Config:
        use_enum_values = True


class GraphData(BaseModel):
    """Complete graph data structure."""
    nodes: List[GraphNode] = Field(default_factory=list, description="List of nodes")
    relationships: List[GraphRelationship] = Field(default_factory=list, description="List of relationships")
    statistics: Dict[str, int] = Field(default_factory=dict, description="Graph statistics")


class AnalysisResult(BaseModel):
    """Result of codebase analysis."""
    entities_processed: int = Field(..., description="Number of entities processed")
    relationships_processed: int = Field(..., description="Number of relationships processed")
    files_processed: int = Field(..., description="Number of files processed")
    processing_time: float = Field(..., description="Total processing time in seconds")
    graph_statistics: Dict[str, int] = Field(default_factory=dict, description="Final graph statistics")
    processed_files: List[str] = Field(default_factory=list, description="List of processed file paths")


class QueryResult(BaseModel):
    """Result of a graph query."""
    success: bool = Field(..., description="Whether the query was successful")
    query: str = Field(..., description="Original query string")
    cypher_query: Optional[str] = Field(None, description="Generated Cypher query")
    results: List[Dict[str, Any]] = Field(default_factory=list, description="Query results")
    count: int = Field(default=0, description="Number of results")
    execution_time: float = Field(default=0.0, description="Query execution time")
    error_message: Optional[str] = Field(None, description="Error message if query failed")
    suggestions: List[str] = Field(default_factory=list, description="Query suggestions")


class GraphStatistics(BaseModel):
    """Graph statistics and metrics."""
    total_nodes: int = Field(default=0, description="Total number of nodes")
    total_relationships: int = Field(default=0, description="Total number of relationships")
    node_counts: Dict[str, int] = Field(default_factory=dict, description="Count by node type")
    relationship_counts: Dict[str, int] = Field(default_factory=dict, description="Count by relationship type")
    top_connected_nodes: List[Dict[str, Any]] = Field(default_factory=list, description="Most connected nodes")
    complexity_metrics: Dict[str, float] = Field(default_factory=dict, description="Code complexity metrics")


class VisualizationData(BaseModel):
    """Data structure for graph visualization."""
    nodes: List[Dict[str, Any]] = Field(default_factory=list, description="Visualization nodes")
    edges: List[Dict[str, Any]] = Field(default_factory=list, description="Visualization edges")
    layout: Optional[str] = Field(None, description="Layout algorithm used")
    filters: Dict[str, Any] = Field(default_factory=dict, description="Applied filters")


class CodeEntity(BaseModel):
    """Represents a code entity extracted from PHP analysis."""
    id: str = Field(..., description="Unique identifier")
    type: str = Field(..., description="Entity type")
    name: str = Field(..., description="Entity name")
    namespace: Optional[str] = Field(None, description="Namespace")
    file_path: str = Field(..., description="Source file path")
    line_number: Optional[int] = Field(None, description="Line number in source file")
    visibility: Optional[str] = Field(None, description="Visibility (public, private, protected)")
    is_abstract: bool = Field(default=False, description="Whether entity is abstract")
    is_final: bool = Field(default=False, description="Whether entity is final")
    is_static: bool = Field(default=False, description="Whether entity is static")
    parameters: List[Dict[str, Any]] = Field(default_factory=list, description="Method/function parameters")
    return_type: Optional[str] = Field(None, description="Return type")
    doc_comment: Optional[str] = Field(None, description="Documentation comment")
    additional_metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class CodeRelationship(BaseModel):
    """Represents a relationship between code entities."""
    from_entity: str = Field(..., description="Source entity ID")
    to_entity: str = Field(..., description="Target entity ID")  
    relationship_type: str = Field(..., description="Type of relationship")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional relationship metadata")