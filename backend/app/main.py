# backend/app/main.py
# FIX v6.3.1 — Audit Fix:
#   1. Daftarkan router timing_forecast (sebelumnya TIDAK terdaftar → semua /timing/* = 404)
#   2. Update version string ke 6.3.1
#   3. Tambah /api/health response detail

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import logging
import time

from .config   import settings
from .database import init_db
from .routers  import auth, energy, profile, user, analytics, risk, report, almanac
from .routers  import market_v2
from .routers  import market_data
from .routers  import timing_forecast, ai_analyst   # FIX: tambahkan import ini

# ── Logging ──────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

# ── FastAPI App ───────────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    version="6.3.1",   # FIX: update version
    description="Chinese Metaphysics Financial Oracle — 天機財市 v6.3.1",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# ── CORS ──────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Middleware ────────────────────────────────────────────────────
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    response.headers["X-Process-Time"] = f"{(time.time()-start)*1000:.1f}ms"
    return response

# ── Exception handlers ────────────────────────────────────────────
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": exc.errors(), "body": str(exc.body)},
    )

@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )

# ── Startup ───────────────────────────────────────────────────────
@app.on_event("startup")
async def startup_event():
    logger.info(f"Starting TianJi CaiShi v6.3.1")
    try:
        init_db()
        logger.info("Database initialized")
    except Exception as e:
        logger.error(f"Database init failed: {e}")

# ── Health ────────────────────────────────────────────────────────
@app.get("/api/health", tags=["health"])
def health_check():
    return {
        "status":   "healthy",
        "version":  "6.3.1",
        "app":      "TianJi CaiShi",
        "fixes":    ["bazi_engine_v2", "market_prices_live", "timing_forecast_router",
                     "pillar_explanations", "watchlist_useful_god"],
    }

@app.get("/api/ping", tags=["health"])
def ping():
    return {"pong": True}

# ── Routers ───────────────────────────────────────────────────────
PREFIX = settings.API_PREFIX   # /api/v1

app.include_router(auth.router,             prefix=PREFIX)
app.include_router(energy.router,           prefix=PREFIX)
app.include_router(profile.router,          prefix=PREFIX)
app.include_router(user.router,             prefix=PREFIX)
app.include_router(market_v2.router,        prefix=PREFIX)
app.include_router(market_data.router,       prefix=PREFIX)
app.include_router(analytics.router,        prefix=PREFIX)
app.include_router(risk.router,             prefix=PREFIX)
app.include_router(report.router,           prefix=PREFIX)
app.include_router(almanac.router,          prefix=PREFIX)
app.include_router(timing_forecast.router,  prefix=PREFIX)   # FIX: router baru
app.include_router(ai_analyst.router,       prefix=PREFIX)   # NEW: AI analyst router

logger.info(f"All routers registered under {PREFIX}")
logger.info("v6.3.1 — timing_forecast router ACTIVE")
