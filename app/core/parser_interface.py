"""Interface for executing PHP parser via subprocess."""

import asyncio
import json
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.core.config import get_settings
from app.models.graph_models import CodeEntity, CodeRelationship


class PHPParserInterface:
    """Interface to execute PHP parser via subprocess."""

    def __init__(self):
        self.settings = get_settings()
        self.php_executable = self.settings.php_executable
        self.parser_script = Path(self.settings.php_parser_script)

    async def analyze_directory(
        self, 
        directory: str, 
        exclude_patterns: Optional[List[str]] = None,
        include_tests: bool = False,
        max_file_size_mb: int = 10
    ) -> Dict[str, Any]:
        """
        Analyze a PHP directory using the existing PHP parser.
        
        Args:
            directory: Path to the directory to analyze
            exclude_patterns: Patterns to exclude from analysis
            include_tests: Whether to include test files
            max_file_size_mb: Maximum file size to process
            
        Returns:
            Dictionary containing parsed entities and relationships
        """
        # Prepare options for PHP parser
        options = {
            "exclude_patterns": exclude_patterns or self.settings.default_exclude_patterns,
            "include_tests": include_tests,
            "max_file_size": max_file_size_mb
        }
        
        # Create temporary file for options
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(options, f)
            options_file = f.name
        
        try:
            # Execute PHP parser
            cmd = [
                self.php_executable,
                str(self.parser_script),
                directory,
                options_file
            ]
            
            start_time = time.time()
            
            # Run subprocess asynchronously
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            processing_time = time.time() - start_time
            
            if process.returncode != 0:
                error_msg = stderr.decode('utf-8') if stderr else "Unknown error"
                raise RuntimeError(f"PHP parser failed: {error_msg}")
            
            # Parse JSON output
            try:
                result = json.loads(stdout.decode('utf-8'))
                result['processing_time'] = processing_time
                return result
            except json.JSONDecodeError as e:
                raise RuntimeError(f"Failed to parse PHP parser output: {e}")
                
        finally:
            # Clean up temporary file
            Path(options_file).unlink(missing_ok=True)

    async def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """
        Analyze a single PHP file.
        
        Args:
            file_path: Path to the PHP file to analyze
            
        Returns:
            Dictionary containing parsed entities and relationships
        """
        cmd = [
            self.php_executable,
            str(self.parser_script),
            "--single-file",
            file_path
        ]
        
        start_time = time.time()
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await process.communicate()
        processing_time = time.time() - start_time
        
        if process.returncode != 0:
            error_msg = stderr.decode('utf-8') if stderr else "Unknown error"
            raise RuntimeError(f"PHP parser failed for file {file_path}: {error_msg}")
        
        try:
            result = json.loads(stdout.decode('utf-8'))
            result['processing_time'] = processing_time
            return result
        except json.JSONDecodeError as e:
            raise RuntimeError(f"Failed to parse PHP parser output for {file_path}: {e}")

    def parse_entities(self, raw_entities: List[Dict[str, Any]]) -> List[CodeEntity]:
        """
        Convert raw entity data from PHP parser to CodeEntity objects.
        
        Args:
            raw_entities: Raw entity data from PHP parser
            
        Returns:
            List of CodeEntity objects
        """
        entities = []
        
        for raw_entity in raw_entities:
            try:
                entity = CodeEntity(
                    id=raw_entity.get('id', ''),
                    type=raw_entity.get('type', ''),
                    name=raw_entity.get('name', ''),
                    namespace=raw_entity.get('namespace'),
                    file_path=raw_entity.get('file', ''),
                    line_number=raw_entity.get('metadata', {}).get('line'),
                    visibility=raw_entity.get('metadata', {}).get('visibility'),
                    is_abstract=raw_entity.get('metadata', {}).get('abstract', False),
                    is_final=raw_entity.get('metadata', {}).get('final', False),
                    is_static=raw_entity.get('metadata', {}).get('static', False),
                    parameters=raw_entity.get('metadata', {}).get('parameters', []),
                    return_type=raw_entity.get('metadata', {}).get('returnType'),
                    doc_comment=raw_entity.get('metadata', {}).get('docComment'),
                    additional_metadata=raw_entity.get('metadata', {})
                )
                entities.append(entity)
            except Exception as e:
                # Log error but continue processing
                print(f"Error parsing entity {raw_entity.get('name', 'unknown')}: {e}")
                continue
        
        return entities

    def parse_relationships(self, raw_relationships: List[Dict[str, Any]]) -> List[CodeRelationship]:
        """
        Convert raw relationship data from PHP parser to CodeRelationship objects.
        
        Args:
            raw_relationships: Raw relationship data from PHP parser
            
        Returns:
            List of CodeRelationship objects
        """
        relationships = []
        
        for raw_rel in raw_relationships:
            try:
                relationship = CodeRelationship(
                    from_entity=raw_rel.get('from', ''),
                    to_entity=raw_rel.get('to', ''),
                    relationship_type=raw_rel.get('type', ''),
                    metadata=raw_rel.get('metadata', {})
                )
                relationships.append(relationship)
            except Exception as e:
                # Log error but continue processing
                print(f"Error parsing relationship: {e}")
                continue
        
        return relationships

    async def validate_php_setup(self) -> Dict[str, Any]:
        """
        Validate that PHP and the parser script are available.
        
        Returns:
            Dictionary with validation results
        """
        result = {
            "php_available": False,
            "parser_script_exists": False,
            "php_version": None,
            "errors": []
        }
        
        # Check PHP executable
        try:
            process = await asyncio.create_subprocess_exec(
                self.php_executable,
                "--version",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                result["php_available"] = True
                version_line = stdout.decode('utf-8').split('\n')[0]
                result["php_version"] = version_line
            else:
                result["errors"].append(f"PHP executable error: {stderr.decode('utf-8')}")
                
        except FileNotFoundError:
            result["errors"].append(f"PHP executable not found: {self.php_executable}")
        except Exception as e:
            result["errors"].append(f"PHP validation error: {str(e)}")
        
        # Check parser script
        if self.parser_script.exists():
            result["parser_script_exists"] = True
        else:
            result["errors"].append(f"Parser script not found: {self.parser_script}")
        
        return result

    async def get_parser_info(self) -> Dict[str, Any]:
        """
        Get information about the PHP parser.
        
        Returns:
            Dictionary with parser information
        """
        if not self.parser_script.exists():
            return {"error": "Parser script not found"}
        
        try:
            cmd = [
                self.php_executable,
                str(self.parser_script),
                "--info"
            ]
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                try:
                    return json.loads(stdout.decode('utf-8'))
                except json.JSONDecodeError:
                    return {"info": stdout.decode('utf-8')}
            else:
                return {"error": stderr.decode('utf-8')}
                
        except Exception as e:
            return {"error": str(e)}