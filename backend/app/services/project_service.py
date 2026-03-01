from datetime import datetime, timedelta
from typing import Optional
import uuid
import base64
import json

from app.models.project import (
    Project, ProjectCreate, ProjectUpdate, ProjectList, DeleteResponse
)
from app.utils.aws_helpers import DynamoDBHelper
from app.config import settings


class ProjectService:
    def __init__(self):
        self.db = DynamoDBHelper()
        self.table_name = settings.DYNAMODB_PROJECTS_TABLE
    
    async def create_project(self, user_id: str, data: ProjectCreate) -> Project:
        """Create a new project"""
        project_id = str(uuid.uuid4())
        now = datetime.utcnow()
        
        # Create project item for DynamoDB
        item = {
            'projectId': project_id,
            'ownerId': user_id,
            'name': data.name,
            'description': data.description,
            'createdAt': now.isoformat(),
            'updatedAt': now.isoformat(),
            'progressStage': 'idea',
            'metadata': {
                'lastAccessedAt': now.isoformat(),
                'diagramCount': 0,
                'debugSessionCount': 0
            }
        }
        
        # Store in DynamoDB
        await self.db.put_item(self.table_name, item)
        
        # Return Project model
        project = Project(
            project_id=project_id,
            owner_id=user_id,
            name=data.name,
            description=data.description,
            created_at=now,
            updated_at=now,
            progress_stage="idea"
        )
        
        return project
    
    async def get_projects(self, user_id: str, limit: int = 20, offset: int = 0) -> ProjectList:
        """Get all projects for a user with pagination"""
        # DynamoDB doesn't support offset-based pagination, so we'll use a workaround
        # For proper pagination, we should use LastEvaluatedKey, but to maintain API compatibility
        # we'll fetch more items and slice them
        
        # Query using owner-index GSI
        all_projects = []
        last_evaluated_key = None
        
        # Fetch enough items to cover offset + limit
        items_needed = offset + limit
        
        while len(all_projects) < items_needed:
            query_params = {
                'table_name': self.table_name,
                'key_condition_expression': 'ownerId = :owner_id',
                'expression_attribute_values': {':owner_id': user_id},
                'limit': min(100, items_needed - len(all_projects)),
                'exclusive_start_key': last_evaluated_key,
                'index_name': 'owner-index',
                'scan_index_forward': False  # Sort by createdAt descending
            }
            
            try:
                result = await self.db.query_items(**query_params)
                items = result['items']
                last_evaluated_key = result.get('last_evaluated_key')
                
                # Filter out deleted projects
                for item in items:
                    if 'deletedAt' not in item or item.get('deletedAt') is None:
                        all_projects.append(self._item_to_project(item))
                
                # If no more items, break
                if not last_evaluated_key:
                    break
            except Exception as e:
                # If GSI doesn't exist yet, return empty list
                # In production, you'd want to handle this more gracefully
                print(f"Error querying projects: {e}")
                break
        
        # Sort by creation date (newest first) - already sorted by GSI but ensure it
        all_projects.sort(key=lambda p: p.created_at, reverse=True)
        
        # Apply pagination
        total = len(all_projects)
        paginated_projects = all_projects[offset:offset + limit]
        
        return ProjectList(
            projects=paginated_projects,
            total=total,
            limit=limit,
            offset=offset
        )
    
    async def get_project(self, project_id: str, user_id: str) -> Optional[Project]:
        """Get a specific project"""
        # Get item from DynamoDB using composite key
        key = {
            'projectId': project_id,
            'ownerId': user_id
        }
        
        item = await self.db.get_item(self.table_name, key)
        
        if not item:
            return None
        
        # Check if deleted
        if item.get('deletedAt') is not None:
            return None
        
        return self._item_to_project(item)
    
    async def update_project(self, project_id: str, user_id: str, data: ProjectUpdate) -> Project:
        """Update a project"""
        project = await self.get_project(project_id, user_id)
        
        if not project:
            raise ValueError("Project not found")
        
        # Build update expression
        update_parts = []
        expression_values = {}
        
        if data.name is not None:
            update_parts.append("name = :name")
            expression_values[':name'] = data.name
        
        if data.description is not None:
            update_parts.append("description = :description")
            expression_values[':description'] = data.description
        
        if data.progress_stage is not None:
            update_parts.append("progressStage = :progress_stage")
            expression_values[':progress_stage'] = data.progress_stage
        
        # Always update updatedAt
        now = datetime.utcnow()
        update_parts.append("updatedAt = :updated_at")
        expression_values[':updated_at'] = now.isoformat()
        
        if not update_parts:
            return project
        
        update_expression = "SET " + ", ".join(update_parts)
        
        # Update in DynamoDB
        key = {
            'projectId': project_id,
            'ownerId': user_id
        }
        
        updated_item = await self.db.update_item(
            self.table_name,
            key,
            update_expression,
            expression_values
        )
        
        return self._item_to_project(updated_item)
    
    async def delete_project(self, project_id: str, user_id: str) -> DeleteResponse:
        """Soft delete a project"""
        project = await self.get_project(project_id, user_id)
        
        if not project:
            raise ValueError("Project not found")
        
        # Soft delete by setting deletedAt timestamp
        deleted_at = datetime.utcnow()
        recovery_deadline = deleted_at + timedelta(days=30)
        
        key = {
            'projectId': project_id,
            'ownerId': user_id
        }
        
        update_expression = "SET deletedAt = :deleted_at"
        expression_values = {
            ':deleted_at': deleted_at.isoformat()
        }
        
        await self.db.update_item(
            self.table_name,
            key,
            update_expression,
            expression_values
        )
        
        return DeleteResponse(
            message="Project soft-deleted successfully",
            deleted_at=deleted_at.isoformat(),
            recovery_deadline=recovery_deadline.isoformat()
        )
    
    def _item_to_project(self, item: dict) -> Project:
        """Convert DynamoDB item to Project model"""
        return Project(
            project_id=item['projectId'],
            owner_id=item['ownerId'],
            name=item['name'],
            description=item['description'],
            created_at=datetime.fromisoformat(item['createdAt']),
            updated_at=datetime.fromisoformat(item['updatedAt']),
            deleted_at=datetime.fromisoformat(item['deletedAt']) if item.get('deletedAt') else None,
            progress_stage=item.get('progressStage', 'idea'),
            innovation_score=item.get('innovationScore'),
            confidence_score=item.get('confidenceScore')
        )
    
    async def _scan_user_projects(self, user_id: str) -> list[Project]:
        """Fallback method to scan all projects for a user (less efficient)"""
        # This is a simplified implementation
        # In production, you'd want to implement proper scanning with pagination
        projects = []
        
        # Note: This is a placeholder - actual implementation would need
        # to use DynamoDB scan operation which isn't in the helper yet
        # For now, return empty list as fallback
        return projects
