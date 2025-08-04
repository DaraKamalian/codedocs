"""Configuration management for CodeRAG application."""

import os
from typing import Optional, List
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""
    
    # Application
    app_name: str = "CodeRAG"
    app_version: str = "2.0.0"
    debug: bool = Field(default=False, env="DEBUG")
    
    # API
    api_prefix: str = "/api/v1"
    
    # Neo4j Database
    neo4j_uri: str = Field(default="neo4j://127.0.0.1:7687", env="NEO4J_URI")
    neo4j_username: str = Field(default="neo4j", env="NEO4J_USERNAME")
    neo4j_password: str = Field(default="coderag123", env="NEO4J_PASSWORD")
    neo4j_database: str = Field(default="neo4j", env="NEO4J_DATABASE")
    
    # OpenAI/LLM
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4", env="OPENAI_MODEL")
    openai_temperature: float = Field(default=0.1, env="OPENAI_TEMPERATURE")
    
    # PHP Parser
    php_executable: str = Field(default="php", env="PHP_EXECUTABLE")
    php_parser_script: str = Field(
        default="php_parser/parser.php", 
        env="PHP_PARSER_SCRIPT"
    )
    
    # Analysis Configuration
    default_batch_size: int = Field(default=1000, env="DEFAULT_BATCH_SIZE")
    max_file_size_mb: int = Field(default=10, env="MAX_FILE_SIZE_MB")
    default_exclude_patterns: List[str] = Field(
        default=[
            "vendor", "node_modules", ".git", "cache", "tmp", 
            "temp", "logs", "storage", "tests", "test"
        ]
    )
    
    # Query Configuration
    max_query_results: int = Field(default=100, env="MAX_QUERY_RESULTS")
    query_timeout_seconds: int = Field(default=30, env="QUERY_TIMEOUT_SECONDS")
    
    # Web Interface
    enable_web_interface: bool = Field(default=True, env="ENABLE_WEB_INTERFACE")
    static_files_dir: str = Field(default="frontend/static", env="STATIC_FILES_DIR")
    templates_dir: str = Field(default="frontend/templates", env="TEMPLATES_DIR")
    
    # Security
    secret_key: str = Field(
        default="your-secret-key-change-this-in-production",
        env="SECRET_KEY"
    )
    allowed_hosts: str = Field(default="*", env="ALLOWED_HOSTS")
    
    # Logging
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_file: Optional[str] = Field(default=None, env="LOG_FILE")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    def get_neo4j_config(self) -> dict:
        """Get Neo4j configuration dictionary."""
        return {
            "uri": self.neo4j_uri,
            "username": self.neo4j_username,
            "password": self.neo4j_password,
            "database": self.neo4j_database,
        }

    def get_openai_config(self) -> dict:
        """Get OpenAI configuration dictionary."""
        return {
            "api_key": self.openai_api_key,
            "model": self.openai_model,
            "temperature": self.openai_temperature,
        }

    def get_php_parser_config(self) -> dict:
        """Get PHP parser configuration dictionary."""
        return {
            "php_executable": self.php_executable,
            "parser_script": self.php_parser_script,
        }


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get application settings."""
    return settings