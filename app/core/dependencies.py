"""FastAPI dependency injection setup."""

from functools import lru_cache
from typing import AsyncGenerator

from app.core.config import get_settings, Settings
from app.services.graph_service import GraphService
from app.services.analysis_service import AnalysisService


@lru_cache()
def get_settings_cached() -> Settings:
    """Get cached settings instance."""
    return get_settings()


# Global service instances
_graph_service: GraphService = None
_analysis_service: AnalysisService = None


async def get_graph_service() -> GraphService:
    """Get graph service instance."""
    global _graph_service
    if _graph_service is None:
        _graph_service = GraphService()
        await _graph_service.initialize()
    return _graph_service


async def get_analysis_service() -> AnalysisService:
    """Get analysis service instance."""
    global _analysis_service
    if _analysis_service is None:
        graph_service = await get_graph_service()
        _analysis_service = AnalysisService(graph_service)
    return _analysis_service


async def cleanup_services():
    """Cleanup services on application shutdown."""
    global _graph_service, _analysis_service
    
    if _graph_service:
        await _graph_service.close()
        _graph_service = None
    
    _analysis_service = None