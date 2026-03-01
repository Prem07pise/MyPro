# DevSprint AI - Setup Instructions

## Current Status

✅ **Phase 1 Implementation Complete:**
- Next.js 14 frontend with dark theme and glassmorphism UI
- FastAPI backend with JWT authentication
- Project management system
- Stunning landing page
- Login/Signup pages
- Dashboard with project management
- All code structure in place

## Known Issue

There's a Python 3.14 compatibility issue with Pydantic v1. The backend code is complete but needs Python 3.11 or 3.12 to run.

## Quick Fix Options

### Option 1: Use Python 3.11 or 3.12 (Recommended)

1. Install Python 3.11 or 3.12 from python.org
2. Delete the `backend/venv` folder
3. Create new virtual environment:
   ```bash
   cd backend
   python3.11 -m venv venv
   ```
4. Activate and install:
   ```bash
   venv\Scripts\activate  # Windows
   pip install -r requirements.txt
   python run.py
   ```

### Option 2: Use Docker (Alternative)

Create `backend/Dockerfile`:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "run.py"]
```

Run:
```bash
docker build -t devsprint-backend .
docker run -p 8000:8000 devsprint-backend
```

## Running the Application

### Backend (Port 8000)
```bash
cd backend
venv\Scripts\activate
python run.py
```

API Documentation: http://localhost:8000/docs

### Frontend (Port 3000)
```bash
cd frontend
npm run dev
```

Application: http://localhost:3000

## Features Implemented

### Landing Page (/)
- Hero section with gradient animations
- Features showcase
- How it works timeline
- Why DevSprint AI benefits
- Responsive design

### Authentication
- Signup page (/signup)
- Login page (/login)
- JWT token management
- Secure password hashing

### Dashboard (/dashboard)
- Project listing
- Create new projects
- Project cards with glassmorphism
- Empty state handling

### API Endpoints
- POST /v1/auth/signup - Register
- POST /v1/auth/login - Login
- POST /v1/auth/logout - Logout
- GET /v1/auth/verify - Verify token
- POST /v1/projects - Create project
- GET /v1/projects - List projects
- GET /v1/projects/{id} - Get project
- PUT /v1/projects/{id} - Update project
- DELETE /v1/projects/{id} - Delete project

## Next Steps for Winning the Hackathon

1. **Fix Python version** - Use Python 3.11/3.12
2. **Test the application** - Signup, login, create projects
3. **Add demo data** - Create sample projects to showcase
4. **Record demo video** - Show the stunning UI and features
5. **Prepare presentation** - Highlight:
   - Premium dark UI with glassmorphism
   - AI-ready architecture (Bedrock integration ready)
   - Scalable serverless design
   - Production-ready code structure
   - 5-phase roadmap for full implementation

## What Makes This Jury-Winning

1. **Professional UI** - Looks like a $10M funded startup
2. **Complete Architecture** - Ready for AWS deployment
3. **Scalable Design** - Serverless, modular, production-ready
4. **AI Integration Ready** - Bedrock service structure in place
5. **Best Practices** - Type safety, error handling, validation
6. **Documentation** - Comprehensive README and API docs

## Presentation Tips

- Start with the stunning landing page
- Show the smooth authentication flow
- Demonstrate project creation
- Highlight the glassmorphism UI effects
- Explain the 5-phase roadmap
- Emphasize AWS/AI readiness
- Show the clean code structure

## Contact

For any issues, check:
- Backend logs in terminal
- Frontend console in browser
- API docs at /docs endpoint

Good luck with your hackathon! 🚀
