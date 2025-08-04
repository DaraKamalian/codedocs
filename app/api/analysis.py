"""API endpoints for codebase analysis operations."""

from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi import status

from app.core.dependencies import get_analysis_service
from app.services.analysis_service import AnalysisService
from app.models.api_models import (
    AnalysisRequest,
    AnalysisResponse,
    StatsResponse,
)

router = APIRouter()


@router.post(
    "/analyze",
    response_model=AnalysisResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze PHP Codebase",
    description="Analyze a PHP codebase and build the knowledge graph"
)
async def analyze_codebase(
    request: AnalysisRequest,
    analysis_service: AnalysisService = Depends(get_analysis_service)
) -> AnalysisResponse:
    """Analyze a PHP codebase and build the knowledge graph."""
    try:
        result = await analysis_service.analyze_codebase(request)
        
        return AnalysisResponse(
            success=True,
            message=f"Analysis completed successfully in {result.processing_time:.2f}s",
            data={
                "entities_processed": result.entities_processed,
                "relationships_processed": result.relationships_processed,
                "files_processed": result.files_processed,
                "processing_time": result.processing_time,
                "graph_statistics": result.graph_statistics,
                "processed_files_count": len(result.processed_files)
            },
            processing_time=result.processing_time
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}"
        )


@router.post(
    "/analyze-file",
    response_model=AnalysisResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze Single PHP File",
    description="Analyze a single PHP file and add to knowledge graph"
)
async def analyze_single_file(
    file_path: str,
    analysis_service: AnalysisService = Depends(get_analysis_service)
) -> AnalysisResponse:
    """Analyze a single PHP file."""
    try:
        result = await analysis_service.analyze_single_file(file_path)
        
        return AnalysisResponse(
            success=True,
            message=f"File analysis completed in {result.processing_time:.2f}s",
            data={
                "entities_processed": result.entities_processed,
                "relationships_processed": result.relationships_processed,
                "files_processed": result.files_processed,
                "processing_time": result.processing_time,
                "processed_files": result.processed_files
            },
            processing_time=result.processing_time
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"File analysis failed: {str(e)}"
        )


@router.get(
    "/validate",
    response_model=Dict[str, Any],
    summary="Validate Codebase",
    description="Validate a codebase path for analysis"
)
async def validate_codebase(
    codebase_path: str,
    analysis_service: AnalysisService = Depends(get_analysis_service)
) -> Dict[str, Any]:
    """Validate a codebase for analysis."""
    try:
        result = await analysis_service.validate_codebase(codebase_path)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Validation failed: {str(e)}"
        )


@router.get(
    "/estimate-time",
    response_model=Dict[str, Any],
    summary="Estimate Analysis Time",
    description="Estimate analysis time for a codebase"
)
async def estimate_analysis_time(
    codebase_path: str,
    analysis_service: AnalysisService = Depends(get_analysis_service)
) -> Dict[str, Any]:
    """Estimate analysis time for a codebase."""
    try:
        result = await analysis_service.estimate_analysis_time(codebase_path)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Time estimation failed: {str(e)}"
        )


@router.get(
    "/supported-types",
    response_model=Dict[str, Any],
    summary="Get Supported File Types",
    description="Get list of supported file types for analysis"
)
async def get_supported_file_types(
    analysis_service: AnalysisService = Depends(get_analysis_service)
) -> Dict[str, Any]:
    """Get supported file types."""
    try:
        file_types = await analysis_service.get_supported_file_types()
        return {
            "supported_types": file_types,
            "primary_type": "php",
            "description": "Currently supports PHP file analysis"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get supported types: {str(e)}"
        )


@router.get(
    "/health",
    response_model=Dict[str, Any],
    summary="Analysis Service Health",
    description="Check health of analysis service components"
)
async def analysis_health_check(
    analysis_service: AnalysisService = Depends(get_analysis_service)
) -> Dict[str, Any]:
    """Check analysis service health."""
    try:
        result = await analysis_service.health_check()
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Health check failed: {str(e)}"
        )