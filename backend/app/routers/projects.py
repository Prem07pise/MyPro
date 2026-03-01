from fastapi import APIRouter, HTTPException, status, Depends, Request
from fastapi.security import HTTPAuthorizationCredentials

from app.models.project import (
    Project, ProjectCreate, ProjectUpdate, ProjectList, DeleteResponse
)
from app.services.project_service import ProjectService
from app.middleware.auth_middleware import security, verify_jwt_token


router = APIRouter(prefix="/v1/projects", tags=["projects"])
project_service = ProjectService()


@router.post("", response_model=Project, status_code=status.HTTP_201_CREATED)
async def create_project(
    data: ProjectCreate,
    request: Request,
    token_payload = Depends(verify_jwt_token)
):
    """Create a new project"""
    user_id = request.state.user_id
    project = await project_service.create_project(user_id, data)
    return project


@router.get("", response_model=ProjectList)
async def get_projects(
    request: Request,
    limit: int = 20,
    offset: int = 0,
    token_payload = Depends(verify_jwt_token)
):
    """Get all projects for the authenticated user"""
    user_id = request.state.user_id
    
    # Validate pagination parameters
    if limit < 1 or limit > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Limit must be between 1 and 100"
        )
    
    if offset < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Offset must be non-negative"
        )
    
    projects = await project_service.get_projects(user_id, limit, offset)
    return projects



@router.get("/{project_id}", response_model=Project)
async def get_project(
    project_id: str,
    request: Request,
    token_payload = Depends(verify_jwt_token)
):
    """Get a specific project"""
    user_id = request.state.user_id
    
    try:
        project = await project_service.get_project(project_id, user_id)
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        return project
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )


@router.put("/{project_id}", response_model=Project)
async def update_project(
    project_id: str,
    data: ProjectUpdate,
    request: Request,
    token_payload = Depends(verify_jwt_token)
):
    """Update a project"""
    user_id = request.state.user_id
    
    try:
        project = await project_service.update_project(project_id, user_id, data)
        return project
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )


@router.delete("/{project_id}", response_model=DeleteResponse)
async def delete_project(
    project_id: str,
    request: Request,
    token_payload = Depends(verify_jwt_token)
):
    """Delete a project (soft delete)"""
    user_id = request.state.user_id
    
    try:
        response = await project_service.delete_project(project_id, user_id)
        return response
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
