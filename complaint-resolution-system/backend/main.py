"""
Main FastAPI Application Entry Point
AI-Powered Complaint Resolution System
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import uvicorn
import time

from app.api.routes import complaints, users, analytics, departments, auth
from app.core.config import settings
from app.database.mongodb import connect_to_mongo, close_mongo_connection
from app.services.ml_service import MLService

# Initialize ML Service
ml_service = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    print("🚀 Starting AI Complaint Resolution System...")
    
    # Connect to MongoDB
    await connect_to_mongo()
    print("✅ MongoDB connected")
    
    # Initialize ML models
    global ml_service
    ml_service = MLService()
    await ml_service.load_models()
    print("✅ ML models loaded")
    
    yield
    
    # Shutdown
    print("🔄 Shutting down...")
    await close_mongo_connection()
    print("✅ MongoDB disconnected")


# Create FastAPI app
app = FastAPI(
    title="AI Complaint Resolution System",
    description="Intelligent complaint analysis and auto-resolution platform",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Middleware for request timing
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


# Exception Handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Internal server error",
            "error": str(exc)
        }
    )


# Health Check
@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - Health check"""
    return {
        "success": True,
        "message": "AI Complaint Resolution System API",
        "version": "1.0.0",
        "status": "active",
        "docs": "/docs"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check"""
    return {
        "success": True,
        "status": "healthy",
        "services": {
            "api": "running",
            "database": "connected",
            "ml_models": "loaded"
        }
    }


# Include Routers
app.include_router(
    auth.router,
    prefix="/api/v1/auth",
    tags=["Authentication"]
)

app.include_router(
    complaints.router,
    prefix="/api/v1/complaints",
    tags=["Complaints"]
)

app.include_router(
    users.router,
    prefix="/api/v1/users",
    tags=["Users"]
)

app.include_router(
    analytics.router,
    prefix="/api/v1/analytics",
    tags=["Analytics"]
)

app.include_router(
    departments.router,
    prefix="/api/v1/departments",
    tags=["Departments"]
)


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
