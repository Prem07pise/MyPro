# 🚀 DevSprint AI Platform - Running Servers

## ✅ Status: LIVE

Both servers are now running and ready for your demo!

## 🌐 Access URLs

### Frontend Application
- **URL**: http://localhost:3000
- **Status**: ✅ Running
- **Features**:
  - Landing page with animated gradients
  - User authentication (signup/login)
  - Project dashboard
  - Architecture builder (drag-and-drop)
  - DebugBuddy AI code analyzer
  - Real-time WebSocket notifications
  - Premium UI with glassmorphism effects

### Backend API
- **URL**: http://localhost:8000
- **Status**: ✅ Running
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/v1/health
- **Features**:
  - JWT authentication
  - Project management
  - Diagram persistence
  - Debug session history
  - WebSocket support
  - AWS integration ready

## 🎯 Quick Start Demo Flow

1. **Open Frontend**: Navigate to http://localhost:3000
2. **Sign Up**: Create a new account
3. **Create Project**: Add your first hackathon project
4. **Architecture Builder**: Design your system architecture
5. **DebugBuddy**: Analyze and debug code
6. **Showcase**: View all features in action

## 🛠️ Server Management

### Check Server Status
```bash
# Backend health check
curl http://localhost:8000/v1/health

# Frontend status
curl -I http://localhost:3000
```

### Restart Servers (if needed)
```bash
# Backend
cd backend
python run.py

# Frontend (in new terminal)
cd frontend
npm run dev
```

## 📊 API Endpoints

### Authentication
- POST `/v1/auth/signup` - Create new account
- POST `/v1/auth/login` - User login
- GET `/v1/auth/me` - Get current user

### Projects
- GET `/v1/projects` - List all projects
- POST `/v1/projects` - Create new project
- GET `/v1/projects/{id}` - Get project details
- PUT `/v1/projects/{id}` - Update project
- DELETE `/v1/projects/{id}` - Delete project

### Architecture Diagrams
- POST `/v1/diagrams` - Save diagram
- GET `/v1/diagrams/{project_id}` - Get diagram
- PUT `/v1/diagrams/{diagram_id}` - Update diagram
- DELETE `/v1/diagrams/{diagram_id}` - Delete diagram

### Debug Sessions
- POST `/v1/debug/analyze` - Analyze code
- GET `/v1/debug/sessions` - Get debug history
- GET `/v1/debug/sessions/{session_id}` - Get session details

### WebSocket
- WS `/ws?token={jwt_token}` - Real-time notifications

## 🎨 Demo Features to Showcase

1. **Landing Page**: Stunning animations and glassmorphism
2. **Authentication**: Smooth signup/login flow
3. **Dashboard**: Project cards with progress tracking
4. **Architecture Builder**: 
   - Drag-and-drop blocks (Frontend, Backend, Database, AI, AWS)
   - Connect blocks with arrows
   - Zoom and pan canvas
   - Save/load diagrams
5. **DebugBuddy**:
   - Multi-language code editor
   - AI-powered analysis
   - Fix suggestions
   - Session history
6. **Real-time Updates**: WebSocket notifications
7. **Showcase Page**: Interactive feature demos

## 🎭 Presentation Tips

- Start with the landing page to show the premium UI
- Demonstrate the full workflow: signup → create project → design architecture → debug code
- Highlight the real-time features and smooth animations
- Show the API documentation at /docs
- Emphasize the AWS-ready infrastructure

## 🔧 Troubleshooting

If servers stop responding:
1. Check if processes are still running
2. Look for error messages in terminal
3. Restart servers using commands above
4. Verify .env file exists in backend/

## 📝 Notes

- Backend runs on port 8000
- Frontend runs on port 3000
- CORS is configured for both ports
- JWT tokens expire after 24 hours
- WebSocket heartbeat every 30 seconds

---

**Ready for your jury presentation! 🎉**
