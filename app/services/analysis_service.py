"""Core analysis service that orchestrates PHP parsing and graph operations."""

import asyncio
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.core.parser_interface import PHPParserInterface
from app.services.graph_service import GraphService
from app.models.graph_models import AnalysisResult, CodeEntity, CodeRelationship
from app.models.api_models import AnalysisRequest


class AnalysisService:
    """Service for orchestrating codebase analysis."""
    
    def __init__(self, graph_service: GraphService):
        self.graph_service = graph_service
        self.php_parser = PHPParserInterface()
    
    async def analyze_codebase(self, request: AnalysisRequest) -> AnalysisResult:
        """
        Analyze a PHP codebase and build the knowledge graph.
        
        Args:
            request: Analysis request parameters
            
        Returns:
            Analysis result with statistics
        """
        start_time = time.time()
        
        try:
            # Validate codebase path
            codebase_path = Path(request.codebase_path)
            if not codebase_path.exists():
                raise ValueError(f"Codebase path does not exist: {request.codebase_path}")
            
            if not codebase_path.is_dir():
                raise ValueError(f"Codebase path is not a directory: {request.codebase_path}")
            
            # Clear existing graph if requested
            if request.clear_existing:
                await self.graph_service.clear_graph()
            
            # Parse PHP codebase
            parse_result = await self.php_parser.analyze_directory(
                directory=str(codebase_path),
                exclude_patterns=request.exclude_patterns,
                include_tests=request.include_tests,
                max_file_size_mb=request.max_file_size_mb
            )
            
            # Convert parsed data to domain objects
            entities = self.php_parser.parse_entities(parse_result.get('entities', []))
            relationships = self.php_parser.parse_relationships(parse_result.get('relationships', []))
            
            # Insert entities into graph
            entities_inserted = await self.graph_service.insert_entities(entities)
            
            # Insert relationships into graph
            relationships_inserted = await self.graph_service.insert_relationships(relationships)
            
            # Get final statistics
            stats = await self.graph_service.get_statistics()
            
            total_time = time.time() - start_time
            
            return AnalysisResult(
                entities_processed=entities_inserted,
                relationships_processed=relationships_inserted,
                files_processed=parse_result.get('files_processed', 0),
                processing_time=total_time,
                graph_statistics=stats.node_counts,
                processed_files=parse_result.get('processed_files', [])
            )
            
        except Exception as e:
            total_time = time.time() - start_time
            raise RuntimeError(f"Analysis failed after {total_time:.2f}s: {str(e)}")
    
    async def analyze_single_file(self, file_path: str) -> AnalysisResult:
        """
        Analyze a single PHP file.
        
        Args:
            file_path: Path to the PHP file
            
        Returns:
            Analysis result
        """
        start_time = time.time()
        
        try:
            # Validate file path
            file_path_obj = Path(file_path)
            if not file_path_obj.exists():
                raise ValueError(f"File does not exist: {file_path}")
            
            if not file_path_obj.is_file():
                raise ValueError(f"Path is not a file: {file_path}")
            
            # Parse single file
            parse_result = await self.php_parser.analyze_file(file_path)
            
            # Convert parsed data to domain objects
            entities = self.php_parser.parse_entities(parse_result.get('entities', []))
            relationships = self.php_parser.parse_relationships(parse_result.get('relationships', []))
            
            # Insert into graph
            entities_inserted = await self.graph_service.insert_entities(entities)
            relationships_inserted = await self.graph_service.insert_relationships(relationships)
            
            total_time = time.time() - start_time
            
            return AnalysisResult(
                entities_processed=entities_inserted,
                relationships_processed=relationships_inserted,
                files_processed=1,
                processing_time=total_time,
                graph_statistics={},
                processed_files=[file_path]
            )
            
        except Exception as e:
            total_time = time.time() - start_time
            raise RuntimeError(f"File analysis failed after {total_time:.2f}s: {str(e)}")
    
    async def get_analysis_progress(self, operation_id: str) -> Dict[str, Any]:
        """
        Get progress of an ongoing analysis operation.
        
        Args:
            operation_id: Unique identifier for the operation
            
        Returns:
            Progress information
        """
        # This would be implemented with a proper job queue in production
        # For now, return a simple status
        return {
            "operation_id": operation_id,
            "status": "completed",  # In real implementation: pending, running, completed, failed
            "progress": 100,
            "message": "Analysis completed"
        }
    
    async def validate_codebase(self, codebase_path: str) -> Dict[str, Any]:
        """
        Validate a codebase for analysis.
        
        Args:
            codebase_path: Path to the codebase
            
        Returns:
            Validation results
        """
        result = {
            "valid": False,
            "path_exists": False,
            "is_directory": False,
            "contains_php_files": False,
            "estimated_file_count": 0,
            "estimated_size_mb": 0,
            "warnings": [],
            "errors": []
        }
        
        try:
            path_obj = Path(codebase_path)
            
            # Check if path exists
            if path_obj.exists():
                result["path_exists"] = True
                
                # Check if it's a directory
                if path_obj.is_dir():
                    result["is_directory"] = True
                    
                    # Count PHP files and estimate size
                    php_files = list(path_obj.rglob("*.php"))
                    result["contains_php_files"] = len(php_files) > 0
                    result["estimated_file_count"] = len(php_files)
                    
                    # Estimate total size
                    total_size = 0
                    for file in php_files[:100]:  # Sample first 100 files for size estimation
                        try:
                            total_size += file.stat().st_size
                        except OSError:
                            continue
                    
                    if php_files:
                        avg_size = total_size / min(len(php_files), 100)
                        estimated_total_size = avg_size * len(php_files)
                        result["estimated_size_mb"] = estimated_total_size / (1024 * 1024)
                    
                    # Check for common directories that should be excluded
                    common_dirs = ["vendor", "node_modules", ".git"]
                    for dir_name in common_dirs:
                        if (path_obj / dir_name).exists():
                            result["warnings"].append(f"Found {dir_name} directory - consider excluding it")
                    
                    # Warnings for large codebases
                    if result["estimated_file_count"] > 10000:
                        result["warnings"].append(f"Large codebase ({result['estimated_file_count']} PHP files) - analysis may take time")
                    
                    if result["estimated_size_mb"] > 500:
                        result["warnings"].append(f"Large codebase size ({result['estimated_size_mb']:.1f}MB) - consider using exclusion patterns")
                    
                    # All checks passed
                    if result["contains_php_files"]:
                        result["valid"] = True
                    else:
                        result["errors"].append("No PHP files found in directory")
                        
                else:
                    result["errors"].append("Path is not a directory")
            else:
                result["errors"].append("Path does not exist")
                
        except Exception as e:
            result["errors"].append(f"Validation error: {str(e)}")
        
        return result
    
    async def get_supported_file_types(self) -> List[str]:
        """Get list of supported file types for analysis."""
        return ["php"]
    
    async def estimate_analysis_time(self, codebase_path: str) -> Dict[str, Any]:
        """
        Estimate analysis time for a codebase.
        
        Args:
            codebase_path: Path to the codebase
            
        Returns:
            Time estimation
        """
        validation = await self.validate_codebase(codebase_path)
        
        if not validation["valid"]:
            return {
                "estimated_seconds": 0,
                "estimated_minutes": 0,
                "confidence": "low",
                "factors": ["Invalid codebase"]
            }
        
        file_count = validation["estimated_file_count"]
        size_mb = validation["estimated_size_mb"]
        
        # Rough estimation based on file count and size
        # These numbers would be calibrated based on real performance data
        base_time = 5  # Base overhead in seconds
        time_per_file = 0.1  # Seconds per file
        time_per_mb = 2  # Additional seconds per MB
        
        estimated_seconds = base_time + (file_count * time_per_file) + (size_mb * time_per_mb)
        
        # Add safety buffer
        estimated_seconds *= 1.5
        
        confidence = "high"
        factors = []
        
        if file_count > 5000:
            estimated_seconds *= 1.2
            confidence = "medium"
            factors.append("Large number of files")
        
        if size_mb > 100:
            estimated_seconds *= 1.3
            confidence = "medium"
            factors.append("Large codebase size")
        
        return {
            "estimated_seconds": int(estimated_seconds),
            "estimated_minutes": int(estimated_seconds / 60),
            "confidence": confidence,
            "factors": factors,
            "file_count": file_count,
            "size_mb": round(size_mb, 1)
        }
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Perform health check of analysis components.
        
        Returns:
            Health status of all components
        """
        result = {
            "overall_healthy": True,
            "components": {}
        }
        
        # Check PHP parser
        try:
            php_validation = await self.php_parser.validate_php_setup()
            result["components"]["php_parser"] = {
                "healthy": php_validation["php_available"] and php_validation["parser_script_exists"],
                "details": php_validation
            }
        except Exception as e:
            result["components"]["php_parser"] = {
                "healthy": False,
                "error": str(e)
            }
        
        # Check graph service
        try:
            graph_connected = await self.graph_service.test_connection()
            result["components"]["graph_service"] = {
                "healthy": graph_connected,
                "connected": graph_connected
            }
        except Exception as e:
            result["components"]["graph_service"] = {
                "healthy": False,
                "error": str(e)
            }
        
        # Update overall health
        result["overall_healthy"] = all(
            comp.get("healthy", False) 
            for comp in result["components"].values()
        )
        
        return result