"""Neo4j graph database service with LangChain integration."""

import time
from typing import Any, Dict, List, Optional

from langchain_neo4j import Neo4jGraph, GraphCypherQAChain
from langchain_openai import ChatOpenAI
from neo4j import GraphDatabase

from app.core.config import get_settings
from app.models.graph_models import (
    GraphNode, 
    GraphRelationship, 
    GraphStatistics,
    CodeEntity,
    CodeRelationship,
    QueryResult
)


class GraphService:
    """Service for managing Neo4j graph database operations."""
    
    def __init__(self):
        self.settings = get_settings()
        self._neo4j_graph: Optional[Neo4jGraph] = None
        self._driver = None
        self._qa_chain: Optional[GraphCypherQAChain] = None
        
    async def initialize(self) -> None:
        """Initialize Neo4j connections and LangChain components."""
        try:
            # Initialize Neo4j driver
            self._driver = GraphDatabase.driver(
                self.settings.neo4j_uri,
                auth=(self.settings.neo4j_username, self.settings.neo4j_password)
            )
            
            # Test basic connection first
            with self._driver.session() as session:
                session.run("RETURN 1 as test")
            
            # Try to initialize LangChain Neo4j Graph (may fail if APOC not available)
            try:
                self._neo4j_graph = Neo4jGraph(
                    url=self.settings.neo4j_uri,
                    username=self.settings.neo4j_username,
                    password=self.settings.neo4j_password,
                    database=self.settings.neo4j_database
                )
                
                # Initialize QA Chain if OpenAI is configured and Neo4j Graph works
                if self.settings.openai_api_key:
                    llm = ChatOpenAI(
                        api_key=self.settings.openai_api_key,
                        model=self.settings.openai_model,
                        temperature=self.settings.openai_temperature
                    )
                    
                    self._qa_chain = GraphCypherQAChain.from_llm(
                        llm=llm,
                        graph=self._neo4j_graph,
                        verbose=True,
                        return_intermediate_steps=True,
                        top_k=self.settings.max_query_results,
                        allow_dangerous_requests=True
                    )
            except Exception as langchain_error:
                print(f"Warning: LangChain Neo4j Graph initialization failed: {langchain_error}")
                print("Natural language queries will not be available. Basic graph operations will work.")
                self._neo4j_graph = None
                self._qa_chain = None
            
            # Create indexes
            await self.create_indexes()
            
        except Exception as e:
            raise RuntimeError(f"Failed to initialize graph service: {e}")
    
    async def test_connection(self) -> bool:
        """Test the Neo4j connection."""
        try:
            if not self._driver:
                return False
                
            with self._driver.session() as session:
                result = session.run("RETURN 1 as test")
                return bool(result.single())
        except Exception:
            return False
    
    async def create_indexes(self) -> None:
        """Create necessary indexes for performance."""
        indexes = [
            "CREATE INDEX IF NOT EXISTS FOR (c:Class) ON (c.name)",
            "CREATE INDEX IF NOT EXISTS FOR (c:Class) ON (c.id)",
            "CREATE INDEX IF NOT EXISTS FOR (m:Method) ON (m.name)",
            "CREATE INDEX IF NOT EXISTS FOR (m:Method) ON (m.id)",
            "CREATE INDEX IF NOT EXISTS FOR (f:Function) ON (f.name)",
            "CREATE INDEX IF NOT EXISTS FOR (f:Function) ON (f.id)",
            "CREATE INDEX IF NOT EXISTS FOR (p:Property) ON (p.name)",
            "CREATE INDEX IF NOT EXISTS FOR (i:Interface) ON (i.name)",
            "CREATE INDEX IF NOT EXISTS FOR (t:Trait) ON (t.name)",
            "CREATE INDEX IF NOT EXISTS FOR (file:File) ON (file.path)",
            "CREATE INDEX IF NOT EXISTS FOR (ns:Namespace) ON (ns.name)"
        ]
        
        with self._driver.session() as session:
            for index in indexes:
                try:
                    session.run(index)
                except Exception as e:
                    print(f"Warning: Could not create index: {e}")

    async def clear_graph(self) -> None:
        """Clear all nodes and relationships from the graph."""
        with self._driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")

    async def insert_entities(self, entities: List[CodeEntity]) -> int:
        """
        Insert code entities into the graph.
        
        Args:
            entities: List of code entities to insert
            
        Returns:
            Number of entities inserted
        """
        if not entities:
            return 0
            
        # Batch insert entities
        batch_size = self.settings.default_batch_size
        inserted_count = 0
        
        with self._driver.session() as session:
            for i in range(0, len(entities), batch_size):
                batch = entities[i:i + batch_size]
                
                # Prepare batch data
                entity_data = []
                for entity in batch:
                    data = {
                        "id": entity.id,
                        "type": entity.type,
                        "name": entity.name,
                        "namespace": entity.namespace,
                        "file_path": entity.file_path,
                        "line_number": entity.line_number,
                        "visibility": entity.visibility,
                        "is_abstract": entity.is_abstract,
                        "is_final": entity.is_final,
                        "is_static": entity.is_static,
                        "return_type": entity.return_type,
                        "doc_comment": entity.doc_comment,
                        "parameters": entity.parameters
                    }
                    # Remove None values
                    data = {k: v for k, v in data.items() if v is not None}
                    entity_data.append(data)
                
                # Execute batch insert
                cypher = """
                UNWIND $entities AS entity
                CALL {
                    WITH entity
                    MERGE (n {id: entity.id})
                    SET n += entity
                    SET n:Entity
                    SET n += CASE entity.type
                        WHEN 'class' THEN ['Class']
                        WHEN 'interface' THEN ['Interface']
                        WHEN 'trait' THEN ['Trait']
                        WHEN 'method' THEN ['Method']
                        WHEN 'function' THEN ['Function']
                        WHEN 'property' THEN ['Property']
                        WHEN 'file' THEN ['File']
                        WHEN 'namespace' THEN ['Namespace']
                        ELSE []
                    END
                    RETURN count(n) as created
                }
                RETURN sum(created) as totalCreated
                """
                
                result = session.run(cypher, {"entities": entity_data})
                batch_count = result.single()["totalCreated"]
                inserted_count += batch_count
        
        return inserted_count

    async def insert_relationships(self, relationships: List[CodeRelationship]) -> int:
        """
        Insert code relationships into the graph.
        
        Args:
            relationships: List of code relationships to insert
            
        Returns:
            Number of relationships inserted
        """
        if not relationships:
            return 0
            
        batch_size = self.settings.default_batch_size
        inserted_count = 0
        
        with self._driver.session() as session:
            for i in range(0, len(relationships), batch_size):
                batch = relationships[i:i + batch_size]
                
                # Prepare batch data
                rel_data = []
                for rel in batch:
                    rel_data.append({
                        "from_id": rel.from_entity,
                        "to_id": rel.to_entity,
                        "type": rel.relationship_type,
                        "metadata": rel.metadata
                    })
                
                # Create relationships without APOC
                for rel_item in rel_data:
                    try:
                        rel_type = rel_item['type'].upper().replace(' ', '_').replace('-', '_')
                        cypher = f"""
                        MATCH (from {{id: $from_id}})
                        MATCH (to {{id: $to_id}})
                        MERGE (from)-[r:{rel_type}]->(to)
                        SET r += $metadata
                        RETURN count(r) as created
                        """
                        result = session.run(cypher, rel_item)
                        inserted_count += result.single()["created"]
                    except Exception as inner_e:
                        print(f"Failed to create relationship: {inner_e}")
                        continue
        
        return inserted_count

    async def execute_cypher(
        self, 
        cypher: str, 
        parameters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Execute a Cypher query directly.
        
        Args:
            cypher: Cypher query string
            parameters: Query parameters
            
        Returns:
            Query results as list of dictionaries
        """
        with self._driver.session() as session:
            result = session.run(cypher, parameters or {})
            return [record.data() for record in result]

    async def natural_language_query(self, question: str) -> QueryResult:
        """
        Process a natural language query using LangChain.
        
        Args:
            question: Natural language question
            
        Returns:
            Query result with generated Cypher and results
        """
        if not self._qa_chain:
            return QueryResult(
                success=False,
                query=question,
                error_message="Natural language querying not available (OpenAI not configured)",
                suggestions=["Configure OpenAI API key to enable natural language queries"]
            )
        
        start_time = time.time()
        
        try:
            # Execute the chain
            response = await self._qa_chain.ainvoke({"query": question})
            
            execution_time = time.time() - start_time
            
            # Extract information from response
            cypher_query = None
            if "intermediate_steps" in response:
                for step in response["intermediate_steps"]:
                    if "query" in step:
                        cypher_query = step["query"]
                        break
            
            # Get the results
            results = []
            if "result" in response:
                # Try to parse structured results
                result_text = response["result"]
                # For now, return as text - could be enhanced to parse structured data
                results = [{"answer": result_text}]
            
            return QueryResult(
                success=True,
                query=question,
                cypher_query=cypher_query,
                results=results,
                count=len(results),
                execution_time=execution_time
            )
            
        except Exception as e:
            return QueryResult(
                success=False,
                query=question,
                error_message=str(e),
                execution_time=time.time() - start_time,
                suggestions=self._get_query_suggestions()
            )

    async def get_statistics(self) -> GraphStatistics:
        """Get comprehensive graph statistics."""
        with self._driver.session() as session:
            # Get node counts by type
            node_result = session.run("""
                MATCH (n)
                RETURN labels(n)[0] as type, count(n) as count
                ORDER BY count DESC
            """)
            
            node_counts = {}
            total_nodes = 0
            for record in node_result:
                node_type = record["type"]
                count = record["count"]
                node_counts[node_type] = count
                total_nodes += count
            
            # Get relationship counts by type
            rel_result = session.run("""
                MATCH ()-[r]->()
                RETURN type(r) as type, count(r) as count
                ORDER BY count DESC
            """)
            
            relationship_counts = {}
            total_relationships = 0
            for record in rel_result:
                rel_type = record["type"]
                count = record["count"]
                relationship_counts[rel_type] = count
                total_relationships += count
            
            # Get top connected nodes
            connected_result = session.run("""
                MATCH (n)
                WITH n, size((n)--()) as degree
                ORDER BY degree DESC
                LIMIT 10
                RETURN n.name as name, n.type as type, degree
            """)
            
            top_connected = []
            for record in connected_result:
                top_connected.append({
                    "name": record["name"],
                    "type": record["type"],
                    "degree": record["degree"]
                })
            
            return GraphStatistics(
                total_nodes=total_nodes,
                total_relationships=total_relationships,
                node_counts=node_counts,
                relationship_counts=relationship_counts,
                top_connected_nodes=top_connected
            )

    async def get_visualization_data(
        self, 
        node_types: Optional[List[str]] = None,
        relationship_types: Optional[List[str]] = None,
        max_nodes: int = 500
    ) -> Dict[str, Any]:
        """
        Get data formatted for graph visualization.
        
        Args:
            node_types: Filter by node types
            relationship_types: Filter by relationship types
            max_nodes: Maximum number of nodes to return
            
        Returns:
            Visualization data with nodes and edges
        """
        # Build query with filters
        node_filter = ""
        if node_types:
            type_conditions = " OR ".join([f"n:{nt}" for nt in node_types])
            node_filter = f"WHERE {type_conditions}"
        
        rel_filter = ""
        if relationship_types:
            rel_filter = f"AND type(r) IN {relationship_types}"
        
        cypher = f"""
        MATCH (n)
        {node_filter}
        WITH n LIMIT {max_nodes}
        OPTIONAL MATCH (n)-[r]->(m)
        {rel_filter}
        RETURN n, r, m
        """
        
        with self._driver.session() as session:
            result = session.run(cypher)
            
            nodes = {}
            edges = []
            
            for record in result:
                node_n = record["n"]
                relationship = record["r"]
                node_m = record["m"]
                
                # Add source node
                if node_n["id"] not in nodes:
                    nodes[node_n["id"]] = {
                        "id": node_n["id"],
                        "label": node_n.get("name", "Unknown"),
                        "type": node_n.get("type", "unknown"),
                        "group": self._get_node_group(node_n.get("type", "unknown")),
                        "metadata": dict(node_n)
                    }
                
                # Add relationship and target node
                if relationship and node_m:
                    if node_m["id"] not in nodes:
                        nodes[node_m["id"]] = {
                            "id": node_m["id"],
                            "label": node_m.get("name", "Unknown"),
                            "type": node_m.get("type", "unknown"),
                            "group": self._get_node_group(node_m.get("type", "unknown")),
                            "metadata": dict(node_m)
                        }
                    
                    edges.append({
                        "from": node_n["id"],
                        "to": node_m["id"],
                        "label": relationship.type,
                        "type": relationship.type
                    })
            
            return {
                "nodes": list(nodes.values()),
                "edges": edges
            }

    def _get_node_group(self, node_type: str) -> int:
        """Get visualization group for node type."""
        groups = {
            "class": 1,
            "interface": 2,
            "trait": 3,
            "method": 4,
            "function": 5,
            "property": 6,
            "file": 7,
            "namespace": 8
        }
        return groups.get(node_type.lower(), 0)

    def _get_query_suggestions(self) -> List[str]:
        """Get query suggestions for failed queries."""
        return [
            "Show all classes",
            "Find classes that extend BaseController", 
            "List methods in UserService class",
            "What interfaces are implemented by User class",
            "Show all traits used in the codebase",
            "Find functions in the global namespace"
        ]

    async def close(self) -> None:
        """Close database connections."""
        if self._driver:
            self._driver.close()