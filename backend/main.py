"""
Business Brain — FastAPI Application Entry Point
"""
from __future__ import annotations

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from config import settings
from database import init_db

# ── Route imports ─────────────────────────────────────────────────────────────
from app.api.v1.routes import (
    auth,
    products,
    inventory,
    sales,
    purchases,
    invoices,
    whatsapp,
    chat,
    alerts,
    reports,
    fraud,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup / shutdown lifecycle."""
    # Ensure upload directory exists
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    # Auto-create tables in development (Alembic handles prod migrations)
    if settings.ENVIRONMENT == "development":
        init_db()
    yield
    # Cleanup (if needed)


app = FastAPI(
    title="Business Brain — AI COO Platform",
    description="AI-powered operational intelligence for SMBs.",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Static file serving (uploaded documents) ──────────────────────────────────
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# ── API Routers ───────────────────────────────────────────────────────────────
API_PREFIX = "/api/v1"

app.include_router(auth.router, prefix=API_PREFIX, tags=["Auth"])
app.include_router(products.router, prefix=API_PREFIX, tags=["Products"])
app.include_router(inventory.router, prefix=API_PREFIX, tags=["Inventory"])
app.include_router(sales.router, prefix=API_PREFIX, tags=["Sales"])
app.include_router(purchases.router, prefix=API_PREFIX, tags=["Purchases"])
app.include_router(invoices.router, prefix=API_PREFIX, tags=["Invoices"])
app.include_router(whatsapp.router, prefix=API_PREFIX, tags=["WhatsApp"])
app.include_router(chat.router, prefix=API_PREFIX, tags=["AI Chat"])
app.include_router(alerts.router, prefix=API_PREFIX, tags=["Alerts"])
app.include_router(reports.router, prefix=API_PREFIX, tags=["Reports"])
app.include_router(fraud.router, prefix=API_PREFIX, tags=["Fraud"])


@app.get("/", tags=["Health"])
async def root():
    return {
        "service": "Business Brain API",
        "version": "1.0.0",
        "ai_mode": settings.ai_mode,
        "database": "postgresql" if settings.is_postgres else "sqlite",
        "status": "operational",
    }


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "ok"}
