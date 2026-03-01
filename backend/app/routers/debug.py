"""Debug endpoints for DebugBuddy AI module"""

from fastapi import APIRouter, HTTPException, status, Depends, Request
from typing import Dict, Any
from pydantic import BaseModel

from app.services.debug_service import DebugService
from app.middleware.auth_middleware import verify_jwt_token


router = APIRouter(prefix="/v1/projects/{project_id}/debug", tags=["debug"])
debug_service = DebugService()


class CodeAnalysisRequest(BaseModel):
    """Code analysis request"""
    code: str
    language: str


@router.post("", status_code=status.HTTP_201_CREATED)
async def analyze_code(
    project_id: str,
    data: CodeAnalysisRequest,
    request: Request,
    token_payload = Depends(verify_jwt_token)
):
    """
    Analyze code using AI
    
    Requirements: 11.1, 11.2, 18.2
    """
    user_id = request.state.user_id
    
    try:
        result = await debug_service.analyze_code(
            project_id=project_id,
            user_id=user_id,
            code=data.code,
            language=data.language
        )
        
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze code: {str(e)}"
        )


@router.get("/sessions")
async def get_debug_sessions(
    project_id: str,
    request: Request,
    limit: int = 20,
    offset: int = 0,
    token_payload = Depends(verify_jwt_token)
):
    """
    Get debug sessions for a project
    
    Requirements: 12.3, 12.6
    """
    user_id = request.state.user_id
    
    try:
        result = await debug_service.get_project_sessions(
            project_id=project_id,
            user_id=user_id,
            limit=min(limit, 20),  # Max 20 per page
            offset=offset
        )
        
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get debug sessions: {str(e)}"
        )


@router.get("/sessions/{session_id}")
async def get_debug_session(
    project_id: str,
    session_id: str,
    request: Request,
    token_payload = Depends(verify_jwt_token)
):
    """
    Get a specific debug session
    
    Requirements: 12.4, 18.2
    """
    user_id = request.state.user_id
    
    try:
        session = await debug_service.get_session(
            session_id=session_id,
            user_id=user_id
        )
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Debug session not found"
            )
        
        # Verify project association
        if session.get('project_id') != project_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found in this project"
            )
        
        return session
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get debug session: {str(e)}"
        )
