
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine

import models

from routers.auth import router as auth_router

from routers.relationships import router as relationships_router


app = FastAPI(
    title="AI Document Assistant API",
    description="Authentication and Database Relationships API",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500"],
    allow_credentials=False,
    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "DELETE",
        "OPTIONS"
    ],
    allow_headers=[
        "Authorization",
        "Content-Type",
        "X-Class-Test"
    ]
)


# CREATE TABLES

Base.metadata.create_all(bind=engine)


# REGISTER ROUTERS

app.include_router(auth_router)

app.include_router(relationships_router)


@app.get("/")
def home():

    return {
        "message": "AI Document Assistant API is running"
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }
