"""WebSocket Manager for real-time updates"""

from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict, Set, List
import json
import asyncio
from datetime import datetime


class ConnectionManager:
    """Manages WebSocket connections for real-time updates"""
    
    def __init__(self):
        # Store active connections by user_id
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        # Store project subscriptions
        self.project_subscriptions: Dict[str, Set[str]] = {}  # project_id -> set of user_ids
    
    async def connect(self, websocket: WebSocket, user_id: str):
        """Accept and register a new WebSocket connection"""
        await websocket.accept()
        
        if user_id not in self.active_connections:
            self.active_connections[user_id] = set()
        
        self.active_connections[user_id].add(websocket)
        
        # Send connection confirmation
        await self.send_personal_message(
            {
                "type": "connection",
                "status": "connected",
                "timestamp": datetime.utcnow().isoformat(),
                "message": "Connected to DevSprint AI real-time updates"
            },
            websocket
        )
    
    def disconnect(self, websocket: WebSocket, user_id: str):
        """Remove a WebSocket connection"""
        if user_id in self.active_connections:
            self.active_connections[user_id].discard(websocket)
            
            # Clean up empty sets
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
        
        # Remove from project subscriptions
        for project_id in list(self.project_subscriptions.keys()):
            self.project_subscriptions[project_id].discard(user_id)
            if not self.project_subscriptions[project_id]:
                del self.project_subscriptions[project_id]
    
    async def send_personal_message(self, message: dict, websocket: WebSocket):
        """Send a message to a specific WebSocket connection"""
        try:
            await websocket.send_json(message)
        except Exception as e:
            print(f"Error sending message: {e}")
    
    async def send_to_user(self, message: dict, user_id: str):
        """Send a message to all connections of a specific user"""
        if user_id in self.active_connections:
            disconnected = []
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_json(message)
                except Exception:
                    disconnected.append(connection)
            
            # Clean up disconnected connections
            for connection in disconnected:
                self.active_connections[user_id].discard(connection)
    
    async def broadcast_to_project(self, message: dict, project_id: str):
        """Broadcast a message to all users subscribed to a project"""
        if project_id in self.project_subscriptions:
            for user_id in self.project_subscriptions[project_id]:
                await self.send_to_user(message, user_id)
    
    async def subscribe_to_project(self, user_id: str, project_id: str):
        """Subscribe a user to project updates"""
        if project_id not in self.project_subscriptions:
            self.project_subscriptions[project_id] = set()
        
        self.project_subscriptions[project_id].add(user_id)
        
        # Send subscription confirmation
        await self.send_to_user(
            {
                "type": "subscription",
                "status": "subscribed",
                "project_id": project_id,
                "timestamp": datetime.utcnow().isoformat()
            },
            user_id
        )
    
    async def unsubscribe_from_project(self, user_id: str, project_id: str):
        """Unsubscribe a user from project updates"""
        if project_id in self.project_subscriptions:
            self.project_subscriptions[project_id].discard(user_id)
            
            if not self.project_subscriptions[project_id]:
                del self.project_subscriptions[project_id]
    
    async def notify_project_update(self, project_id: str, update_type: str, data: dict):
        """Notify all subscribers about a project update"""
        message = {
            "type": "project_update",
            "update_type": update_type,
            "project_id": project_id,
            "data": data,
            "timestamp": datetime.utcnow().isoformat()
        }
        await self.broadcast_to_project(message, project_id)
    
    async def notify_ai_progress(self, user_id: str, task: str, progress: int, message: str):
        """Notify user about AI task progress"""
        await self.send_to_user(
            {
                "type": "ai_progress",
                "task": task,
                "progress": progress,
                "message": message,
                "timestamp": datetime.utcnow().isoformat()
            },
            user_id
        )
    
    async def notify_diagram_update(self, project_id: str, diagram_data: dict):
        """Notify about diagram updates"""
        await self.notify_project_update(
            project_id,
            "diagram_updated",
            {"diagram": diagram_data}
        )
    
    async def notify_debug_complete(self, user_id: str, session_id: str, analysis: dict):
        """Notify user about completed debug analysis"""
        await self.send_to_user(
            {
                "type": "debug_complete",
                "session_id": session_id,
                "analysis": analysis,
                "timestamp": datetime.utcnow().isoformat()
            },
            user_id
        )
    
    def get_active_users_count(self) -> int:
        """Get count of active users"""
        return len(self.active_connections)
    
    def get_user_connection_count(self, user_id: str) -> int:
        """Get count of connections for a specific user"""
        return len(self.active_connections.get(user_id, set()))


# Global connection manager instance
manager = ConnectionManager()
