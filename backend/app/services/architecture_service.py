"""Architecture Service for diagram management"""

from datetime import datetime
from typing import Optional, Dict, Any, List
import uuid
import json

from app.utils.aws_helpers import S3Helper, DynamoDBHelper
from app.config import settings


class DiagramMetadata:
    """Diagram metadata model"""
    def __init__(
        self,
        diagram_id: str,
        project_id: str,
        owner_id: str,
        name: str,
        s3_key: str,
        created_at: datetime,
        updated_at: datetime,
        block_count: int = 0,
        connector_count: int = 0,
        generated_by_ai: bool = False
    ):
        self.diagram_id = diagram_id
        self.project_id = project_id
        self.owner_id = owner_id
        self.name = name
        self.s3_key = s3_key
        self.created_at = created_at
        self.updated_at = updated_at
        self.block_count = block_count
        self.connector_count = connector_count
        self.generated_by_ai = generated_by_ai


class ArchitectureService:
    """Service for managing architecture diagrams"""
    
    def __init__(self):
        # For Phase 1, use in-memory storage
        # For Phase 2, use S3 and DynamoDB
        self.diagrams_db = {}  # In-memory storage
        self.use_aws = bool(settings.AWS_ACCESS_KEY_ID)
        
        if self.use_aws:
            self.s3_helper = S3Helper()
            self.dynamodb_helper = DynamoDBHelper()
    
    async def save_diagram(
        self,
        project_id: str,
        owner_id: str,
        diagram_data: Dict[str, Any],
        diagram_id: Optional[str] = None,
        name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Save diagram to storage
        
        Args:
            project_id: Project ID
            owner_id: User ID
            diagram_data: Diagram data (blocks, connectors, metadata)
            diagram_id: Optional existing diagram ID for updates
            name: Optional diagram name
        
        Returns:
            Diagram metadata
        """
        now = datetime.utcnow()
        
        if not diagram_id:
            diagram_id = str(uuid.uuid4())
            created_at = now
        else:
            # Get existing diagram to preserve created_at
            existing = await self.get_diagram(diagram_id, owner_id)
            created_at = existing.get('created_at', now) if existing else now
        
        # Extract counts from diagram data
        blocks = diagram_data.get('blocks', [])
        connectors = diagram_data.get('connectors', [])
        block_count = len(blocks)
        connector_count = len(connectors)
        generated_by_ai = diagram_data.get('metadata', {}).get('generatedByAI', False)
        
        diagram_name = name or f"Diagram {diagram_id[:8]}"
        
        if self.use_aws:
            # Save to S3 and DynamoDB
            s3_key = f"diagrams/{project_id}/{diagram_id}.json"
            
            # Upload diagram data to S3
            await self.s3_helper.upload_json(s3_key, diagram_data)
            
            # Save metadata to DynamoDB
            metadata_item = {
                'diagramId': diagram_id,
                'projectId': project_id,
                'ownerId': owner_id,
                'name': diagram_name,
                's3Key': s3_key,
                'createdAt': created_at.isoformat(),
                'updatedAt': now.isoformat(),
                'blockCount': block_count,
                'connectorCount': connector_count,
                'generatedByAI': generated_by_ai
            }
            
            await self.dynamodb_helper.put_item(
                settings.DYNAMODB_DIAGRAMS_TABLE,
                metadata_item
            )
        else:
            # In-memory storage for Phase 1
            self.diagrams_db[diagram_id] = {
                'diagram_id': diagram_id,
                'project_id': project_id,
                'owner_id': owner_id,
                'name': diagram_name,
                'data': diagram_data,
                'created_at': created_at.isoformat(),
                'updated_at': now.isoformat(),
                'block_count': block_count,
                'connector_count': connector_count,
                'generated_by_ai': generated_by_ai
            }
        
        return {
            'diagram_id': diagram_id,
            'project_id': project_id,
            'name': diagram_name,
            'created_at': created_at.isoformat(),
            'updated_at': now.isoformat(),
            'block_count': block_count,
            'connector_count': connector_count,
            'generated_by_ai': generated_by_ai
        }
    
    async def get_diagram(
        self,
        diagram_id: str,
        owner_id: str
    ) -> Optional[Dict[str, Any]]:
        """
        Get diagram by ID
        
        Args:
            diagram_id: Diagram ID
            owner_id: User ID for ownership verification
        
        Returns:
            Diagram data with metadata or None
        """
        if self.use_aws:
            # Get metadata from DynamoDB
            metadata = await self.dynamodb_helper.get_item(
                settings.DYNAMODB_DIAGRAMS_TABLE,
                {'diagramId': diagram_id}
            )
            
            if not metadata:
                return None
            
            # Verify ownership
            if metadata.get('ownerId') != owner_id:
                raise PermissionError("You don't have permission to access this diagram")
            
            # Get diagram data from S3
            s3_key = metadata.get('s3Key')
            diagram_data = await self.s3_helper.download_json(s3_key)
            
            return {
                'diagram_id': metadata.get('diagramId'),
                'project_id': metadata.get('projectId'),
                'name': metadata.get('name'),
                'data': diagram_data,
                'created_at': metadata.get('createdAt'),
                'updated_at': metadata.get('updatedAt'),
                'block_count': metadata.get('blockCount', 0),
                'connector_count': metadata.get('connectorCount', 0),
                'generated_by_ai': metadata.get('generatedByAI', False)
            }
        else:
            # In-memory storage
            diagram = self.diagrams_db.get(diagram_id)
            
            if not diagram:
                return None
            
            # Verify ownership
            if diagram.get('owner_id') != owner_id:
                raise PermissionError("You don't have permission to access this diagram")
            
            return diagram
    
    async def get_project_diagrams(
        self,
        project_id: str,
        owner_id: str
    ) -> List[Dict[str, Any]]:
        """
        Get all diagrams for a project
        
        Args:
            project_id: Project ID
            owner_id: User ID for ownership verification
        
        Returns:
            List of diagram metadata
        """
        if self.use_aws:
            # Query DynamoDB by project_id
            result = await self.dynamodb_helper.query_items(
                settings.DYNAMODB_DIAGRAMS_TABLE,
                'projectId = :project_id',
                {':project_id': project_id}
            )
            
            diagrams = result.get('items', [])
            
            # Filter by owner
            diagrams = [d for d in diagrams if d.get('ownerId') == owner_id]
            
            return [
                {
                    'diagram_id': d.get('diagramId'),
                    'project_id': d.get('projectId'),
                    'name': d.get('name'),
                    'created_at': d.get('createdAt'),
                    'updated_at': d.get('updatedAt'),
                    'block_count': d.get('blockCount', 0),
                    'connector_count': d.get('connectorCount', 0),
                    'generated_by_ai': d.get('generatedByAI', False)
                }
                for d in diagrams
            ]
        else:
            # In-memory storage
            diagrams = [
                d for d in self.diagrams_db.values()
                if d.get('project_id') == project_id and d.get('owner_id') == owner_id
            ]
            
            return [
                {
                    'diagram_id': d.get('diagram_id'),
                    'project_id': d.get('project_id'),
                    'name': d.get('name'),
                    'created_at': d.get('created_at'),
                    'updated_at': d.get('updated_at'),
                    'block_count': d.get('block_count', 0),
                    'connector_count': d.get('connector_count', 0),
                    'generated_by_ai': d.get('generated_by_ai', False)
                }
                for d in diagrams
            ]
    
    async def delete_diagram(
        self,
        diagram_id: str,
        owner_id: str
    ) -> None:
        """
        Delete diagram
        
        Args:
            diagram_id: Diagram ID
            owner_id: User ID for ownership verification
        """
        # Verify ownership first
        diagram = await self.get_diagram(diagram_id, owner_id)
        
        if not diagram:
            raise ValueError("Diagram not found")
        
        if self.use_aws:
            # Delete from S3
            metadata = await self.dynamodb_helper.get_item(
                settings.DYNAMODB_DIAGRAMS_TABLE,
                {'diagramId': diagram_id}
            )
            
            if metadata:
                s3_key = metadata.get('s3Key')
                await self.s3_helper.delete_object(s3_key)
            
            # Delete from DynamoDB
            await self.dynamodb_helper.delete_item(
                settings.DYNAMODB_DIAGRAMS_TABLE,
                {'diagramId': diagram_id}
            )
        else:
            # In-memory storage
            if diagram_id in self.diagrams_db:
                del self.diagrams_db[diagram_id]
