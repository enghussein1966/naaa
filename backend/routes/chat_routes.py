"""
Chat Routes for Medical AI System
"""
from fastapi import (
    APIRouter, 
    HTTPException, 
    Depends, 
    WebSocket, 
    WebSocketDisconnect
)
from pydantic import BaseModel
from typing import Optional, List
import json
import uuid
from datetime import datetime
from ..rbac import rbac_manager, Permission


# Create router
router = APIRouter(prefix="/api/chat", tags=["Live Chat"])


# Pydantic models for request/response
class ChatMessage(BaseModel):
    sender_id: int
    recipient_id: int
    content: str
    timestamp: str
    message_type: str = "text"  # text, image, file, etc.


class ChatSessionRequest(BaseModel):
    doctor_id: int
    patient_id: int
    subject: str


class ChatSessionResponse(BaseModel):
    success: bool
    session_id: Optional[str] = None
    message: Optional[str] = None
    error: Optional[str] = None


class ChatHistoryRequest(BaseModel):
    session_id: str
    limit: int = 50


class ChatHistoryResponse(BaseModel):
    success: bool
    messages: List[ChatMessage]
    error: Optional[str] = None


class ChatSessionInfo(BaseModel):
    session_id: str
    doctor_id: int
    patient_id: int
    subject: str
    created_at: str
    is_active: bool


class ActiveSessionsResponse(BaseModel):
    success: bool
    sessions: List[ChatSessionInfo]
    error: Optional[str] = None


# In-memory storage for chat sessions and messages 
# (in production, this would be in a database)
chat_sessions = {}
chat_messages = {}
active_connections = {}  # WebSocket connections


def require_chat_permission(user_id: int = 1):  # Placeholder
    """
    Dependency to require chat permission
    In a real implementation, this would extract user_id from request
    and check permissions
    """
    # In a real implementation:
    # rbac_manager.require_permission(user_id, Permission.VIEW_ALL_RECORDS)
    pass


@router.post("/session", response_model=ChatSessionResponse)
async def create_chat_session(
    request: ChatSessionRequest,
    user_id: int = Depends(require_chat_permission)
):
    """
    Create a new chat session between doctor and patient
    """
    try:
        # Check user permissions
        if not rbac_manager.check_permission(
            user_id, 
            Permission.VIEW_ALL_RECORDS
        ):
            raise HTTPException(
                status_code=403, 
                detail="Insufficient permissions"
            )
        
        # Generate session ID
        session_id = str(uuid.uuid4())
        
        # Create session
        chat_sessions[session_id] = {
            'session_id': session_id,
            'doctor_id': request.doctor_id,
            'patient_id': request.patient_id,
            'subject': request.subject,
            'created_at': datetime.now().isoformat(),
            'is_active': True
        }
        
        # Initialize message storage for this session
        chat_messages[session_id] = []
        
        return ChatSessionResponse(
            success=True,
            session_id=session_id,
            message="Chat session created successfully"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/message", response_model=ChatSessionResponse)
async def send_chat_message(
    message: ChatMessage,
    user_id: int = Depends(require_chat_permission)
):
    """
    Send a message in a chat session
    """
    try:
        # Check user permissions
        if not rbac_manager.check_permission(user_id, Permission.VIEW_ALL_RECORDS):
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        
        # Validate session exists
        session_exists = False
        for session in chat_sessions.values():
            if ((session['doctor_id'] == message.sender_id and 
                session['patient_id'] == message.recipient_id) or
               (session['doctor_id'] == message.recipient_id and 
                session['patient_id'] == message.sender_id)):
                session_exists = True
                break
        
        if not session_exists:
            raise HTTPException(status_code=404, detail="Chat session not found")
        
        # Store message
        # In a real implementation, we would find the correct session ID
        # For now, we'll add to all sessions (simplified)
        for session_id in chat_messages:
            chat_messages[session_id].append(message)
        
        # Broadcast to active WebSocket connections
        for connection_id, connection in active_connections.items():
            try:
                await connection.send_text(json.dumps(message.dict()))
            except Exception:
                # Remove broken connections
                if connection_id in active_connections:
                    del active_connections[connection_id]
        
        return ChatSessionResponse(
            success=True,
            message="Message sent successfully"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{session_id}", response_model=ChatHistoryResponse)
async def get_chat_history(
    session_id: str,
    limit: int = 50,
    user_id: int = Depends(require_chat_permission)
):
    """
    Get chat history for a session
    """
    try:
        # Check user permissions
        if not rbac_manager.check_permission(user_id, Permission.VIEW_ALL_RECORDS):
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        
        # Validate session exists
        if session_id not in chat_sessions:
            raise HTTPException(status_code=404, detail="Chat session not found")
        
        # Get messages for this session
        messages = chat_messages.get(session_id, [])
        
        # Return last N messages
        if len(messages) > limit:
            recent_messages = messages[-limit:]
        else:
            recent_messages = messages
        
        return ChatHistoryResponse(
            success=True,
            messages=recent_messages
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions", response_model=ActiveSessionsResponse)
async def get_active_sessions(
    user_id: int = Depends(require_chat_permission)
):
    """
    Get list of active chat sessions
    """
    try:
        # Check user permissions
        if not rbac_manager.check_permission(user_id, Permission.VIEW_ALL_RECORDS):
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        
        # Return active sessions
        active_sessions = [
            ChatSessionInfo(**session) 
            for session in chat_sessions.values() 
            if session['is_active']
        ]
        
        return ActiveSessionsResponse(
            success=True,
            sessions=active_sessions
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint for real-time chat
    """
    try:
        # Accept the WebSocket connection
        await websocket.accept()
        
        # Validate session exists
        if session_id not in chat_sessions:
            await websocket.close(code=4004, reason="Invalid session ID")
            return
        
        # Store the connection
        connection_id = str(uuid.uuid4())
        active_connections[connection_id] = websocket
        
        try:
            while True:
                # Receive message
                data = await websocket.receive_text()
                message_data = json.loads(data)
                
                # Create ChatMessage object
                message = ChatMessage(
                    sender_id=message_data['sender_id'],
                    recipient_id=message_data['recipient_id'],
                    content=message_data['content'],
                    timestamp=datetime.now().isoformat(),
                    message_type=message_data.get('message_type', 'text')
                )
                
                # Store message
                chat_messages[session_id].append(message)
                
                # Broadcast to all connections in this session
                for conn_id, connection in active_connections.items():
                    try:
                        await connection.send_text(json.dumps(message.dict()))
                    except Exception:
                        # Remove broken connections
                        if conn_id in active_connections:
                            del active_connections[conn_id]
                        
        except WebSocketDisconnect:
            # Remove the connection when client disconnects
            if connection_id in active_connections:
                del active_connections[connection_id]
                
    except Exception as e:
        # Handle any other exceptions
        if connection_id in active_connections:
            del active_connections[connection_id]
        await websocket.close(code=4000, reason=str(e))


@router.post("/archive/{session_id}", response_model=ChatSessionResponse)
async def archive_chat_session(
    session_id: str,
    user_id: int = Depends(require_chat_permission)
):
    """
    Archive a chat session
    """
    try:
        # Check user permissions
        if not rbac_manager.check_permission(user_id, Permission.SYSTEM_ADMIN):
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        
        # Validate session exists
        if session_id not in chat_sessions:
            raise HTTPException(status_code=404, detail="Chat session not found")
        
        # Archive the session
        chat_sessions[session_id]['is_active'] = False
        chat_sessions[session_id]['archived_at'] = datetime.now().isoformat()
        
        return ChatSessionResponse(
            success=True,
            message="Chat session archived successfully"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))