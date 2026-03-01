"""Integration tests for ProjectService with DynamoDB"""

import pytest
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch
import uuid

from app.services.project_service import ProjectService
from app.models.project import ProjectCreate, ProjectUpdate


@pytest.fixture
def mock_dynamodb_helper():
    """Mock DynamoDBHelper for testing"""
    with patch('app.services.project_service.DynamoDBHelper') as mock:
        helper = MagicMock()
        helper.put_item = AsyncMock()
        helper.get_item = AsyncMock()
        helper.query_items = AsyncMock()
        helper.update_item = AsyncMock()
        mock.return_value = helper
        yield helper


@pytest.mark.asyncio
async def test_create_project_stores_in_dynamodb(mock_dynamodb_helper):
    """Test that creating a project stores it in DynamoDB"""
    service = ProjectService()
    user_id = str(uuid.uuid4())
    
    project_data = ProjectCreate(
        name="Test Project",
        description="Test Description"
    )
    
    # Create project
    project = await service.create_project(user_id, project_data)
    
    # Verify project was created
    assert project.name == "Test Project"
    assert project.description == "Test Description"
    assert project.owner_id == user_id
    assert project.progress_stage == "idea"
    
    # Verify DynamoDB put_item was called
    mock_dynamodb_helper.put_item.assert_called_once()
    call_args = mock_dynamodb_helper.put_item.call_args
    
    # Verify the item structure
    item = call_args[0][1]
    assert item['projectId'] == project.project_id
    assert item['ownerId'] == user_id
    assert item['name'] == "Test Project"
    assert item['description'] == "Test Description"
    assert item['progressStage'] == 'idea'
    assert 'createdAt' in item
    assert 'updatedAt' in item
    assert 'metadata' in item


@pytest.mark.asyncio
async def test_get_project_retrieves_from_dynamodb(mock_dynamodb_helper):
    """Test that getting a project retrieves it from DynamoDB"""
    service = ProjectService()
    project_id = str(uuid.uuid4())
    user_id = str(uuid.uuid4())
    
    # Mock DynamoDB response
    mock_item = {
        'projectId': project_id,
        'ownerId': user_id,
        'name': 'Test Project',
        'description': 'Test Description',
        'createdAt': datetime.utcnow().isoformat(),
        'updatedAt': datetime.utcnow().isoformat(),
        'progressStage': 'idea'
    }
    mock_dynamodb_helper.get_item.return_value = mock_item
    
    # Get project
    project = await service.get_project(project_id, user_id)
    
    # Verify project was retrieved
    assert project is not None
    assert project.project_id == project_id
    assert project.owner_id == user_id
    assert project.name == 'Test Project'
    
    # Verify DynamoDB get_item was called with correct key
    mock_dynamodb_helper.get_item.assert_called_once()
    call_args = mock_dynamodb_helper.get_item.call_args
    key = call_args[0][1]
    assert key['projectId'] == project_id
    assert key['ownerId'] == user_id


@pytest.mark.asyncio
async def test_get_projects_uses_gsi(mock_dynamodb_helper):
    """Test that getting projects uses the owner-index GSI"""
    service = ProjectService()
    user_id = str(uuid.uuid4())
    
    # Mock DynamoDB query response
    mock_items = [
        {
            'projectId': str(uuid.uuid4()),
            'ownerId': user_id,
            'name': f'Project {i}',
            'description': f'Description {i}',
            'createdAt': datetime.utcnow().isoformat(),
            'updatedAt': datetime.utcnow().isoformat(),
            'progressStage': 'idea'
        }
        for i in range(3)
    ]
    mock_dynamodb_helper.query_items.return_value = {
        'items': mock_items,
        'last_evaluated_key': None
    }
    
    # Get projects
    result = await service.get_projects(user_id, limit=10, offset=0)
    
    # Verify projects were retrieved
    assert len(result.projects) == 3
    assert result.total == 3
    
    # Verify DynamoDB query_items was called with GSI
    mock_dynamodb_helper.query_items.assert_called_once()
    call_args = mock_dynamodb_helper.query_items.call_args[1]
    assert call_args['index_name'] == 'owner-index'
    assert call_args['key_condition_expression'] == 'ownerId = :owner_id'
    assert call_args['expression_attribute_values'][':owner_id'] == user_id


@pytest.mark.asyncio
async def test_update_project_updates_dynamodb(mock_dynamodb_helper):
    """Test that updating a project updates DynamoDB"""
    service = ProjectService()
    project_id = str(uuid.uuid4())
    user_id = str(uuid.uuid4())
    
    # Mock existing project
    mock_item = {
        'projectId': project_id,
        'ownerId': user_id,
        'name': 'Old Name',
        'description': 'Old Description',
        'createdAt': datetime.utcnow().isoformat(),
        'updatedAt': datetime.utcnow().isoformat(),
        'progressStage': 'idea'
    }
    mock_dynamodb_helper.get_item.return_value = mock_item
    
    # Mock update response
    updated_item = mock_item.copy()
    updated_item['name'] = 'New Name'
    mock_dynamodb_helper.update_item.return_value = updated_item
    
    # Update project
    update_data = ProjectUpdate(name='New Name')
    project = await service.update_project(project_id, user_id, update_data)
    
    # Verify project was updated
    assert project.name == 'New Name'
    
    # Verify DynamoDB update_item was called
    mock_dynamodb_helper.update_item.assert_called_once()
    call_args = mock_dynamodb_helper.update_item.call_args[0]
    assert call_args[1]['projectId'] == project_id
    assert call_args[1]['ownerId'] == user_id


@pytest.mark.asyncio
async def test_delete_project_soft_deletes_in_dynamodb(mock_dynamodb_helper):
    """Test that deleting a project soft deletes it in DynamoDB"""
    service = ProjectService()
    project_id = str(uuid.uuid4())
    user_id = str(uuid.uuid4())
    
    # Mock existing project
    mock_item = {
        'projectId': project_id,
        'ownerId': user_id,
        'name': 'Test Project',
        'description': 'Test Description',
        'createdAt': datetime.utcnow().isoformat(),
        'updatedAt': datetime.utcnow().isoformat(),
        'progressStage': 'idea'
    }
    mock_dynamodb_helper.get_item.return_value = mock_item
    
    # Delete project
    response = await service.delete_project(project_id, user_id)
    
    # Verify response
    assert response.message == "Project soft-deleted successfully"
    assert response.deleted_at is not None
    assert response.recovery_deadline is not None
    
    # Verify DynamoDB update_item was called to set deletedAt
    mock_dynamodb_helper.update_item.assert_called_once()
    call_args = mock_dynamodb_helper.update_item.call_args[0]
    assert 'deletedAt' in call_args[2]


@pytest.mark.asyncio
async def test_get_projects_filters_deleted_projects(mock_dynamodb_helper):
    """Test that get_projects filters out deleted projects"""
    service = ProjectService()
    user_id = str(uuid.uuid4())
    
    # Mock DynamoDB query response with one deleted project
    mock_items = [
        {
            'projectId': str(uuid.uuid4()),
            'ownerId': user_id,
            'name': 'Active Project',
            'description': 'Active',
            'createdAt': datetime.utcnow().isoformat(),
            'updatedAt': datetime.utcnow().isoformat(),
            'progressStage': 'idea'
        },
        {
            'projectId': str(uuid.uuid4()),
            'ownerId': user_id,
            'name': 'Deleted Project',
            'description': 'Deleted',
            'createdAt': datetime.utcnow().isoformat(),
            'updatedAt': datetime.utcnow().isoformat(),
            'progressStage': 'idea',
            'deletedAt': datetime.utcnow().isoformat()
        }
    ]
    mock_dynamodb_helper.query_items.return_value = {
        'items': mock_items,
        'last_evaluated_key': None
    }
    
    # Get projects
    result = await service.get_projects(user_id, limit=10, offset=0)
    
    # Verify only active project is returned
    assert len(result.projects) == 1
    assert result.projects[0].name == 'Active Project'
