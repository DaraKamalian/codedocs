"""API endpoints for graph visualization and statistics."""

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.core.dependencies import get_graph_service
from app.services.graph_service import GraphService
from app.models.api_models import (
    GraphVisualizationRequest,
    GraphVisualizationResponse,
    StatsResponse,
)

router = APIRouter()


@router.get(
    "/stats",
    response_model=StatsResponse,
    summary="Graph Statistics",
    description="Get comprehensive knowledge graph statistics"
)
async def get_graph_stats(
    graph_service: GraphService = Depends(get_graph_service)
) -> StatsResponse:
    """Get graph statistics."""
    try:
        stats = await graph_service.get_statistics()
        
        return StatsResponse(
            total_nodes=stats.total_nodes,
            total_relationships=stats.total_relationships,
            node_counts=stats.node_counts,
            relationship_counts=stats.relationship_counts,
            complexity_metrics=stats.complexity_metrics,
            last_updated=None  # Could be implemented with metadata tracking
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get statistics: {str(e)}"
        )


@router.post(
    "/visualization",
    response_model=GraphVisualizationResponse,
    summary="Graph Visualization Data",
    description="Get graph data formatted for visualization"
)
async def get_visualization_data(
    request: GraphVisualizationRequest,
    graph_service: GraphService = Depends(get_graph_service)
) -> GraphVisualizationResponse:
    """Get graph data for visualization."""
    try:
        data = await graph_service.get_visualization_data(
            node_types=request.node_types,
            relationship_types=request.relationship_types,
            max_nodes=request.max_nodes
        )
        
        # Get basic statistics
        stats = await graph_service.get_statistics()
        
        return GraphVisualizationResponse(
            nodes=data["nodes"],
            edges=data["edges"],
            statistics={
                "total_nodes_shown": len(data["nodes"]),
                "total_edges_shown": len(data["edges"]),
                "total_nodes_available": stats.total_nodes,
                "total_relationships_available": stats.total_relationships,
                "filters_applied": {
                    "node_types": request.node_types,
                    "relationship_types": request.relationship_types,
                    "max_nodes": request.max_nodes
                }
            },
            layout_info={
                "algorithm": request.layout,
                "recommended_settings": {
                    "physics": len(data["nodes"]) < 1000,
                    "clustering": len(data["nodes"]) > 500
                }
            }
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get visualization data: {str(e)}"
        )


@router.get(
    "/nodes",
    response_model=Dict[str, Any],
    summary="Get Graph Nodes",
    description="Get nodes with optional filtering"
)
async def get_nodes(
    node_type: Optional[str] = Query(None, description="Filter by node type"),
    namespace: Optional[str] = Query(None, description="Filter by namespace"),
    name_pattern: Optional[str] = Query(None, description="Filter by name pattern"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of results"),
    graph_service: GraphService = Depends(get_graph_service)
) -> Dict[str, Any]:
    """Get graph nodes with filtering."""
    try:
        # Build Cypher query with filters
        conditions = []
        params = {"limit": limit}
        
        if node_type:
            conditions.append(f"n:{node_type.capitalize()}")
        
        if namespace:
            conditions.append("n.namespace =~ $namespace")
            params["namespace"] = f"(?i).*{namespace}.*"
        
        if name_pattern:
            conditions.append("n.name =~ $name_pattern")
            params["name_pattern"] = f"(?i).*{name_pattern}.*"
        
        where_clause = " AND ".join(conditions) if conditions else ""
        if where_clause:
            where_clause = f"WHERE {where_clause}"
        
        cypher = f"""
        MATCH (n)
        {where_clause}
        RETURN n
        ORDER BY n.name
        LIMIT $limit
        """
        
        results = await graph_service.execute_cypher(cypher, params)
        
        return {
            "nodes": results,
            "count": len(results),
            "filters": {
                "node_type": node_type,
                "namespace": namespace,
                "name_pattern": name_pattern
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get nodes: {str(e)}"
        )


@router.get(
    "/relationships",
    response_model=Dict[str, Any],
    summary="Get Graph Relationships",
    description="Get relationships with optional filtering"
)
async def get_relationships(
    relationship_type: Optional[str] = Query(None, description="Filter by relationship type"),
    from_node: Optional[str] = Query(None, description="Filter by source node ID"),
    to_node: Optional[str] = Query(None, description="Filter by target node ID"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of results"),
    graph_service: GraphService = Depends(get_graph_service)
) -> Dict[str, Any]:
    """Get graph relationships with filtering."""
    try:
        # Build Cypher query
        match_clause = "MATCH (from)-[r]->(to)"
        conditions = []
        params = {"limit": limit}
        
        if relationship_type:
            match_clause = f"MATCH (from)-[r:{relationship_type}]->(to)"
        
        if from_node:
            conditions.append("from.id = $from_node")
            params["from_node"] = from_node
        
        if to_node:
            conditions.append("to.id = $to_node")
            params["to_node"] = to_node
        
        where_clause = ""
        if conditions:
            where_clause = f"WHERE {' AND '.join(conditions)}"
        
        cypher = f"""
        {match_clause}
        {where_clause}
        RETURN from.id as from_id, from.name as from_name, from.type as from_type,
               to.id as to_id, to.name as to_name, to.type as to_type,
               type(r) as relationship_type, r as relationship_data
        ORDER BY from_name, to_name
        LIMIT $limit
        """
        
        results = await graph_service.execute_cypher(cypher, params)
        
        return {
            "relationships": results,
            "count": len(results),
            "filters": {
                "relationship_type": relationship_type,
                "from_node": from_node,
                "to_node": to_node
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get relationships: {str(e)}"
        )


@router.get(
    "/hierarchy/{class_name}",
    response_model=Dict[str, Any],
    summary="Class Hierarchy",
    description="Get class hierarchy for a specific class"
)
async def get_class_hierarchy(
    class_name: str,
    graph_service: GraphService = Depends(get_graph_service)
) -> Dict[str, Any]:
    """Get class hierarchy (parents and children) for a specific class."""
    try:
        # Get parents (classes this class extends)
        parents_cypher = """
        MATCH path = (c:Class {name: $class_name})-[:EXTENDS*1..10]->(parent:Class)
        RETURN [node in nodes(path) | {name: node.name, namespace: node.namespace}] as hierarchy_path
        ORDER BY length(path)
        """
        
        parents_result = await graph_service.execute_cypher(parents_cypher, {"class_name": class_name})
        
        # Get children (classes that extend this class)
        children_cypher = """
        MATCH (child:Class)-[:EXTENDS]->(c:Class {name: $class_name})
        RETURN child.name as name, child.namespace as namespace
        ORDER BY child.name
        """
        
        children_result = await graph_service.execute_cypher(children_cypher, {"class_name": class_name})
        
        # Get interfaces implemented
        interfaces_cypher = """
        MATCH (c:Class {name: $class_name})-[:IMPLEMENTS]->(i:Interface)
        RETURN i.name as name, i.namespace as namespace
        ORDER BY i.name
        """
        
        interfaces_result = await graph_service.execute_cypher(interfaces_cypher, {"class_name": class_name})
        
        # Get traits used
        traits_cypher = """
        MATCH (c:Class {name: $class_name})-[:USES]->(t:Trait)
        RETURN t.name as name, t.namespace as namespace
        ORDER BY t.name
        """
        
        traits_result = await graph_service.execute_cypher(traits_cypher, {"class_name": class_name})
        
        return {
            "class_name": class_name,
            "hierarchy": {
                "parents": parents_result,
                "children": children_result,
                "interfaces": interfaces_result,
                "traits": traits_result
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get class hierarchy: {str(e)}"
        )


@router.get(
    "/complexity",
    response_model=Dict[str, Any],
    summary="Code Complexity Analysis",
    description="Get code complexity metrics"
)
async def get_complexity_analysis(
    limit: int = Query(20, ge=1, le=100, description="Number of results"),
    graph_service: GraphService = Depends(get_graph_service)
) -> Dict[str, Any]:
    """Get code complexity analysis."""
    try:
        # Classes with most methods
        methods_cypher = """
        MATCH (c:Class)-[:CONTAINS]->(m:Method)
        WITH c, count(m) as method_count
        ORDER BY method_count DESC
        LIMIT $limit
        RETURN c.name as class_name, c.namespace as namespace, method_count
        """
        
        methods_result = await graph_service.execute_cypher(methods_cypher, {"limit": limit})
        
        # Classes with most properties
        properties_cypher = """
        MATCH (c:Class)-[:CONTAINS]->(p:Property)
        WITH c, count(p) as property_count
        ORDER BY property_count DESC
        LIMIT $limit
        RETURN c.name as class_name, c.namespace as namespace, property_count
        """
        
        properties_result = await graph_service.execute_cypher(properties_cypher, {"limit": limit})
        
        # Most connected classes (highest degree)
        connectivity_cypher = """
        MATCH (c:Class)
        WITH c, size((c)--()) as degree
        ORDER BY degree DESC
        LIMIT $limit
        RETURN c.name as class_name, c.namespace as namespace, degree
        """
        
        connectivity_result = await graph_service.execute_cypher(connectivity_cypher, {"limit": limit})
        
        return {
            "complexity_metrics": {
                "most_methods": methods_result,
                "most_properties": properties_result,
                "most_connected": connectivity_result
            },
            "summary": {
                "total_analyzed": limit,
                "description": "Top classes by various complexity metrics"
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get complexity analysis: {str(e)}"
        )