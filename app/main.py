from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from .config import settings
from .routes import router

_STATIC_DIR = Path(__file__).parent / "static"

limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="JailBreak API",
    docs_url=None if settings.is_production else "/docs",
    redoc_url=None if settings.is_production else "/redoc",
)
app.state.limiter = limiter


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(
        status_code=429,
        content={"detail": "Too many requests. Please wait a moment and try again."},
    )


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if not settings.is_production else settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Session-Token"],
)

app.include_router(router)


if settings.local_mode:
    app.mount("/assets", StaticFiles(directory=str(_STATIC_DIR / "assets")), name="assets")
    app.mount("/icons", StaticFiles(directory=str(_STATIC_DIR / "icons")), name="icons")

    @app.get("/", response_class=HTMLResponse)
    def root():
        return (_STATIC_DIR / "index.html").read_text(encoding="utf-8")
else:
    @app.get("/")
    def root():
        info = {"status": "ok", "api": "/api"}
        if not settings.is_production:
            info["docs"] = "/docs"
        return info
