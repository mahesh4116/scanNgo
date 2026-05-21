from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from contextlib import asynccontextmanager

from app.core.config import settings
from app.api.v1 import auth, users, stores, products, cart, orders, ai, loyalty, admin, fraud, merchant

# ── Rate Limiter ──────────────────────────────────────────────────────────────
limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown events."""
    print(f"🚀 {settings.APP_NAME} starting up...")
    yield
    print("🛑 Shutdown complete.")


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description=(
        "Production-ready backend for AI-powered self-checkout — Scan N Go\n\n"
        "## Features\n"
        "- 🔐 JWT Authentication (access + refresh tokens)\n"
        "- 🛒 Smart Cart Management with Redis cache\n"
        "- 📦 Barcode Scan Lookup (<1ms via Redis + indexed PG)\n"
        "- 📱 QR Code Exit Pass (HMAC-SHA256 signed, one-time use)\n"
        "- 🤖 Gemini AI Shopping Assistant\n"
        "- 🏆 Loyalty Points & Rewards System\n"
        "- 🚨 Fraud Detection & Risk Scoring\n"
        "- ☁️ AWS S3 for all media storage\n"
        "- 📊 Admin Dashboard APIs\n"
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Rate Limiting ─────────────────────────────────────────────────────────────
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


# ── Health Check ──────────────────────────────────────────────────────────────
@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy", "app": settings.APP_NAME, "version": "1.0.0"}


# ── API Routes ────────────────────────────────────────────────────────────────
PREFIX = settings.API_V1_STR
app.include_router(auth.router,     prefix=PREFIX)
app.include_router(users.router,    prefix=PREFIX)
app.include_router(stores.router,   prefix=PREFIX)
app.include_router(products.router, prefix=PREFIX)
app.include_router(cart.router,     prefix=PREFIX)
app.include_router(orders.router,   prefix=PREFIX)
app.include_router(ai.router,       prefix=PREFIX)
app.include_router(loyalty.router,  prefix=PREFIX)
app.include_router(admin.router,    prefix=PREFIX)   # ← NEW: Admin APIs
app.include_router(fraud.router,    prefix=PREFIX)   # ← NEW: Fraud Detection APIs
app.include_router(merchant.router, prefix=PREFIX)


# ── Global Error Handler ──────────────────────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error. Please try again."},
    )
