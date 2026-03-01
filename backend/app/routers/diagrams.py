"""Diagram endpoints for architecture builder"""

from fastapi import APIRouter, HTTPException, status, Depends, Request
from typing import Dict, Any, List
from pydantic import BaseModel

from app.services.architecture_service import ArchitectureService
from app.middleware.auth_middleware import verify_jwt_token


router = APIRouter(prefix="/v1/projects/{project_id}/diagrams", tags=["diagrams"])
architecture_service = ArchitectureService()


class DiagramCreate(BaseModel):
    """Diagram creation request"""
    name: str | None = None
    blocks: List[Dict[str, Any]]
    connectors: List[Dict[str, Any]]
    metadata: Dict[str, Any] | None = None


class DiagramUpdate(BaseModel):
    """Diagram update request"""
    name: str | None = None
    blocks: List[Dict[str, Any]]
    connectors: List[Dict[str, Any]]
    metadata: Dict[str, Any] | None = None


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_diagram(
    project_id: str,
    data: DiagramCreate,
    request: Request,
    token_payload = Depends(verify_jwt_token)
):
    """
    Create a new diagram for a project
    
    Requirements: 8.1, 8.4, 8.6
    """
    user_id = request.state.user_id
    
    try:
        diagram_data = {
            'blocks': data.blocks,
            'connectors': data.connectors,
            'metadata': data.metadata or {}
        }
        
        result = await architecture_service.save_diagram(
            project_id=project_id,
            owner_id=user_id,
            diagram_data=diagram_data,
            name=data.name
        )
        
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create diagram: {str(e)}"
        )


@router.get("")
async def get_project_diagrams(
    project_id: str,
    request: Request,
    token_payload = Depends(verify_jwt_token)
):
    """
    Get all diagrams for a project
    
    Requirements: 8.4, 8.6
    """
    user_id = request.state.user_id
    
    try:
        diagrams = await architecture_service.get_project_diagrams(
            project_id=project_id,
            owner_id=user_id
        )
        
        return {
            'diagrams': diagrams,
            'total': len(diagrams)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get diagrams: {str(e)}"
        )


@router.get("/{diagram_id}")
async def get_diagram(
    project_id: str,
    diagram_id: str,
    request: Request,
    token_payload = Depends(verify_jwt_token)
):
    """
    Get a specific diagram
    
    Requirements: 8.4, 8.5, 18.2
    """
    user_id = request.state.user_id
    
    try:
        diagram = await architecture_service.get_diagram(
            diagram_id=diagram_id,
            owner_id=user_id
        )
        
        if not diagram:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Diagram not found"
            )
        
        # Verify project association
        if diagram.get('project_id') != project_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Diagram not found in this project"
            )
        
        return diagram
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
            detail=f"Failed to get diagram: {str(e)}"
        )


@router.put("/{diagram_id}")
async def update_diagram(
    project_id: str,
    diagram_id: str,
    data: DiagramUpdate,
    request: Request,
    token_payload = Depends(verify_jwt_token)
):
    """
    Update an existing diagram
    
    Requirements: 8.1, 8.4
    """
    user_id = request.state.user_id
    
    try:
        # Verify diagram exists and user owns it
        existing = await architecture_service.get_diagram(
            diagram_id=diagram_id,
            owner_id=user_id
        )
        
        if not existing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Diagram not found"
            )
        
        # Verify project association
        if existing.get('project_id') != project_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Diagram not found in this project"
            )
        
        diagram_data = {
            'blocks': data.blocks,
            'connectors': data.connectors,
            'metadata': data.metadata or {}
        }
        
        result = await architecture_service.save_diagram(
            project_id=project_id,
            owner_id=user_id,
            diagram_data=diagram_data,
            diagram_id=diagram_id,
            name=data.name
        )
        
        return result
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
            detail=f"Failed to update diagram: {str(e)}"
        )


@router.delete("/{diagram_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_diagram(
    project_id: str,
    diagram_id: str,
    request: Request,
    token_payload = Depends(verify_jwt_token)
):
    """
    Delete a diagram
    
    Requirements: 8.4, 18.2
    """
    user_id = request.state.user_id
    
    try:
        # Verify diagram exists and belongs to project
        diagram = await architecture_service.get_diagram(
            diagram_id=diagram_id,
            owner_id=user_id
        )
        
        if not diagram:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Diagram not found"
            )
        
        if diagram.get('project_id') != project_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Diagram not found in this project"
            )
        
        await architecture_service.delete_diagram(
            diagram_id=diagram_id,
            owner_id=user_id
        )
        
        return None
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
            detail=f"Failed to delete diagram: {str(e)}"
        )
