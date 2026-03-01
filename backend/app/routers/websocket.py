"""WebSocket endpoints for real-time updates"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, status
from typing import Optional
import json

from app.services.websocket_manager import manager
from app.middleware.auth_middleware import verify_jwt_token_ws


router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: Optional[str] = Query(None)
):
    """
    WebSocket endpoint for real-time updates
    
    Connect with: ws://localhost:8000/ws?token=<jwt_token>
    
    Message types:
    - connection: Connection established
    - subscription: Subscribed to project updates
    - project_update: Project was updated
    - ai_progress: AI task progress update
    - diagram_update: Diagram was updated
    - debug_complete: Debug analysis completed
    - heartbeat: Keep-alive ping
    """
    
    # Verify authentication
    if not token:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    
    try:
        # Verify JWT token
        user_id = await verify_jwt_token_ws(token)
        if not user_id:
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
    except Exception:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    
    # Connect user
    await manager.connect(websocket, user_id)
    
    try:
        while True:
            # Receive messages from client
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Handle different message types
            message_type = message.get("type")
            
            if message_type == "subscribe":
                # Subscribe to project updates
                project_id = message.get("project_id")
                if project_id:
                    await manager.subscribe_to_project(user_id, project_id)
            
            elif message_type == "unsubscribe":
                # Unsubscribe from project updates
                project_id = message.get("project_id")
                if project_id:
                    await manager.unsubscribe_from_project(user_id, project_id)
            
            elif message_type == "ping":
                # Respond to heartbeat
                await manager.send_to_user(
                    {"type": "pong", "timestamp": message.get("timestamp")},
                    user_id
                )
            
            else:
                # Echo unknown messages back
                await manager.send_to_user(
                    {"type": "error", "message": f"Unknown message type: {message_type}"},
                    user_id
                )
    
    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(websocket, user_id)


@router.get("/ws/stats")
async def websocket_stats():
    """Get WebSocket connection statistics"""
    return {
        "active_users": manager.get_active_users_count(),
        "status": "operational"
    }
