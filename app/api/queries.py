"""API endpoints for querying the knowledge graph."""

from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencies import get_graph_service
from app.services.graph_service import GraphService
from app.models.api_models import (
    QueryRequest,
    QueryResponse,
    CypherQueryRequest,
)

router = APIRouter()


@router.post(
    "/query",
    response_model=QueryResponse,
    status_code=status.HTTP_200_OK,
    summary="Natural Language Query",
    description="Execute a natural language query against the knowledge graph"
)
async def natural_language_query(
    request: QueryRequest,
    graph_service: GraphService = Depends(get_graph_service)
) -> QueryResponse:
    """Execute a natural language query using LangChain."""
    try:
        result = await graph_service.natural_language_query(request.query)
        
        # Apply limit if specified
        if request.limit and result.results:
            result.results = result.results[:request.limit]
            result.count = len(result.results)
        
        return QueryResponse(
            success=result.success,
            query=result.query,
            cypher_query=result.cypher_query if request.include_cypher else None,
            results=result.results,
            count=result.count,
            execution_time=result.execution_time,
            explanation=None,  # Could be enhanced with query explanation
            suggestions=result.suggestions,
            error=result.error_message
        )
        
    except Exception as e:
        return QueryResponse(
            success=False,
            query=request.query,
            results=[],
            count=0,
            execution_time=0.0,
            error=f"Query processing failed: {str(e)}"
        )


@router.post(
    "/cypher",
    response_model=QueryResponse,
    status_code=status.HTTP_200_OK,
    summary="Direct Cypher Query",
    description="Execute a direct Cypher query against the knowledge graph"
)
async def cypher_query(
    request: CypherQueryRequest,
    graph_service: GraphService = Depends(get_graph_service)
) -> QueryResponse:
    """Execute a direct Cypher query."""
    try:
        results = await graph_service.execute_cypher(request.cypher, request.parameters)
        
        # Apply limit if specified
        if request.limit and results:
            results = results[:request.limit]
        
        return QueryResponse(
            success=True,
            query=request.cypher,
            cypher_query=request.cypher,
            results=results,
            count=len(results),
            execution_time=0.0,  # TODO: Add actual timing
            explanation=f"Direct Cypher query executed"
        )
        
    except Exception as e:
        return QueryResponse(
            success=False,
            query=request.cypher,
            results=[],
            count=0,
            execution_time=0.0,
            error=f"Cypher query failed: {str(e)}"
        )


@router.get(
    "/suggestions",
    response_model=Dict[str, List[str]],
    summary="Query Suggestions",
    description="Get suggested queries for the knowledge graph"
)
async def get_query_suggestions() -> Dict[str, List[str]]:
    """Get query suggestions organized by category."""
    return {
        "basic": [
            "Show all classes",
            "List all interfaces",
            "Find all traits",
            "Show all functions"
        ],
        "relationships": [
            "Show classes that extend BaseController",
            "Find classes implementing UserInterface", 
            "List traits used by User class",
            "Show methods in UserService class"
        ],
        "analysis": [
            "Find the most complex classes",
            "Show classes with the most methods",
            "List classes with no dependencies",
            "Find unused interfaces"
        ],
        "architecture": [
            "Show class hierarchy for User",
            "Find all controllers in the application",
            "List all service classes",
            "Show database-related classes"
        ]
    }


@router.get(
    "/examples",
    response_model=Dict[str, Any],
    summary="Query Examples",
    description="Get example queries with expected results"
)
async def get_query_examples() -> Dict[str, Any]:
    """Get example queries with descriptions."""
    return {
        "examples": [
            {
                "category": "Basic Queries",
                "queries": [
                    {
                        "natural_language": "Show all classes",
                        "description": "List all classes in the codebase",
                        "cypher_equivalent": "MATCH (c:Class) RETURN c.name, c.namespace ORDER BY c.name"
                    },
                    {
                        "natural_language": "Find methods in User class",
                        "description": "Show all methods defined in the User class",
                        "cypher_equivalent": "MATCH (c:Class {name: 'User'})-[:CONTAINS]->(m:Method) RETURN m.name, m.visibility"
                    }
                ]
            },
            {
                "category": "Relationship Queries", 
                "queries": [
                    {
                        "natural_language": "Show classes that extend BaseController",
                        "description": "Find all classes inheriting from BaseController",
                        "cypher_equivalent": "MATCH (c:Class)-[:EXTENDS]->(parent:Class {name: 'BaseController'}) RETURN c.name"
                    },
                    {
                        "natural_language": "What interfaces does User implement",
                        "description": "Show interfaces implemented by User class",
                        "cypher_equivalent": "MATCH (c:Class {name: 'User'})-[:IMPLEMENTS]->(i:Interface) RETURN i.name"
                    }
                ]
            }
        ],
        "tips": [
            "Use specific class names for better results",
            "Ask about relationships like 'extends', 'implements', 'uses'",
            "Query for architectural patterns like 'controllers', 'services', 'models'",
            "Ask for metrics like 'most complex' or 'largest classes'"
        ]
    }


@router.get(
    "/schema",
    response_model=Dict[str, Any],
    summary="Graph Schema",
    description="Get the knowledge graph schema information"
)
async def get_graph_schema(
    graph_service: GraphService = Depends(get_graph_service)
) -> Dict[str, Any]:
    """Get graph schema information."""
    try:
        # Get statistics to understand the current schema
        stats = await graph_service.get_statistics()
        
        return {
            "node_types": list(stats.node_counts.keys()),
            "relationship_types": list(stats.relationship_counts.keys()),
            "schema": {
                "Class": {
                    "properties": ["id", "name", "namespace", "file_path", "is_abstract", "is_final"],
                    "relationships": ["EXTENDS", "IMPLEMENTS", "USES", "CONTAINS"]
                },
                "Interface": {
                    "properties": ["id", "name", "namespace", "file_path"],
                    "relationships": ["EXTENDS"]
                },
                "Trait": {
                    "properties": ["id", "name", "namespace", "file_path"],
                    "relationships": []
                },
                "Method": {
                    "properties": ["id", "name", "visibility", "is_static", "is_abstract", "return_type"],
                    "relationships": ["CALLS"]
                },
                "Function": {
                    "properties": ["id", "name", "namespace", "return_type"],
                    "relationships": ["CALLS"]
                },
                "Property": {
                    "properties": ["id", "name", "visibility", "is_static", "type"],
                    "relationships": []
                }
            },
            "statistics": {
                "total_nodes": stats.total_nodes,
                "total_relationships": stats.total_relationships,
                "node_distribution": stats.node_counts,
                "relationship_distribution": stats.relationship_counts
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get schema: {str(e)}"
        )