from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError

from app.routers import auth, projects, websocket, diagrams, debug
from app.middleware.error_handler import error_handler_middleware, validation_exception_handler
from app.config import settings


app = FastAPI(
    title="DevSprint AI API",
    description="AI-powered Hackathon Copilot API with real-time WebSocket support",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Error handling middleware
app.middleware("http")(error_handler_middleware)
app.add_exception_handler(RequestValidationError, validation_exception_handler)

# Include routers
app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(websocket.router)
app.include_router(diagrams.router)
app.include_router(debug.router)


@app.get("/v1/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT,
        "features": {
            "websocket": True,
            "aws_integration": bool(settings.AWS_ACCESS_KEY_ID),
            "cognito": bool(settings.COGNITO_USER_POOL_ID)
        }
    }


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to DevSprint AI API",
        "docs": "/docs",
        "health": "/v1/health",
        "websocket": "/ws?token=<your_jwt_token>"
    }
