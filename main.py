
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
import models
import document_models

from routers.auth import router as auth_router
from routers.relationships import router as relationships_router
from routers.documents import router as documents_router


app = FastAPI(
    title="AI Document Assistant API",
    description="Authentication, Database Relationships and Document Management API",
    version="1.0.0"
)


# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Class-Test"]
)


# Create database tables
Base.metadata.create_all(bind=engine)


# Register API Routers
app.include_router(auth_router)
app.include_router(relationships_router)
app.include_router(documents_router)


# Home API
@app.get("/")
def home():
    return {
        "message": "AI Document Assistant API is running"
    }


# Health Check API
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
