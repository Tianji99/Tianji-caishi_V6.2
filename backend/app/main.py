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
from .routers  import market_cosmic
from .routers  import timing_forecast, ai_analyst, notifications, preferences   # FIX: tambahkan import ini
from .routers  import ticker_profile   # V7: Ticker Profiler router
from .routers  import screener        # V7: Multi‑Bagger Screener router
from .routers  import dna             # V7: DNA (Metafisika Profile) router
from .routers  import daily           # V7.1: Daily cosmic router
from .routers  import metaphysics     # V7: Comprehensive metaphysics engine
from .routers  import websocket       # V7 FASE 9: Real-time WebSocket updates
from .routers  import location        # V7: Location energy router

# ── Logging ──────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

# ── FastAPI App ───────────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,   # V7 Upgrade
    description=f"Chinese Metaphysics Financial Oracle — 天機財市 v{settings.APP_VERSION}",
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
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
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
        "version":  settings.APP_VERSION,
        "app":      "TianJi CaiShi",
        "fixes":    ["bazi_engine_v2", "market_cosmic_real", "king_wen_64_unique",
                     "fibonacci_deterministic", "liu_yao_void_dynamic", "energy_score_fix"],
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
app.include_router(market_cosmic.router,     prefix=PREFIX)
app.include_router(analytics.router,        prefix=PREFIX)
app.include_router(risk.router,             prefix=PREFIX)
app.include_router(report.router,           prefix=PREFIX)
app.include_router(almanac.router,          prefix=PREFIX)
app.include_router(timing_forecast.router,  prefix=PREFIX)   # FIX: router baru
app.include_router(ai_analyst.router,       prefix=PREFIX)   # NEW: AI analyst router
app.include_router(notifications.router,     prefix=PREFIX)   # V7: notifications router
app.include_router(preferences.router,       prefix=PREFIX)   # V7: preferences router
app.include_router(ticker_profile.router,    prefix=PREFIX)   # V7: Ticker Profiler router
app.include_router(screener.router,          prefix=PREFIX)   # V7: Multi‑Bagger Screener router
app.include_router(dna.router,               prefix=PREFIX)   # V7: DNA (Metafisika Profile) router
app.include_router(daily.router,             prefix=PREFIX)   # V7.1: Daily cosmic router
app.include_router(metaphysics.router,       prefix=PREFIX)   # V7: Comprehensive metaphysics engine
app.include_router(websocket.router,         prefix=PREFIX)   # V7 FASE 9: Real-time WebSocket updates
app.include_router(location.router,          prefix='')       # V7: Location energy router (already has /api/v1 prefix)

# Compatibility endpoint for frontend calling /ai/analyze
from fastapi import Depends
from .dependencies import get_current_user
from .database import get_db
from .routers.ai_analyst import ai_analyze as ai_analyst_analyze

@app.post(f"{PREFIX}/ai/analyze")
async def ai_analyze_compat(
    current_user = Depends(get_current_user),
    db = Depends(get_db)
):
    """Forward to ai-analyst/analyze for frontend compatibility."""
    return await ai_analyst_analyze(current_user, db)

logger.info(f"All routers registered under {PREFIX}")
logger.info("v7.0.0 — notifications router ACTIVE")
