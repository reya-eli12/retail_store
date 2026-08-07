"""
main.py — FastAPI application factory.
Registers all routers and builds the recommender cache on startup.
"""

from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import products, interactions, users, admin
from app.services.recommender import recommender

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Startup ──────────────────────────────────────────────────────────────
    logger.info("Building recommendation engine product cache...")
    try:
        recommender.build_product_cache()
    except Exception as e:
        logger.error(f"Failed to build cache: {e}")

    logger.info("🚀  API ready.")
    yield
    # ── Shutdown ─────────────────────────────────────────────────────────────
    logger.info("Shutting down.")


app = FastAPI(
    title="FashionAI — Clothing Recommender API (Supabase Edition)",
    description="AI-powered personalised clothing recommendations.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(products.router)
app.include_router(interactions.router)
app.include_router(users.router)
app.include_router(admin.router)


@app.get("/")
def root():
    return {"status": "ok", "message": "FashionAI Recommender API is running (Supabase Edition)"}
