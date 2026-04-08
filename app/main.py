import logging
import os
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


# ---------------------------------------------------------------------------
# When launched via `python -m app`, show the URL only after the server is
# ready to accept connections (i.e. after "Application startup complete").
# ---------------------------------------------------------------------------
_jailbreak_host = os.environ.get("_JAILBREAK_HOST")
_jailbreak_port = os.environ.get("_JAILBREAK_PORT")

if _jailbreak_host and _jailbreak_port:
    _url = f"http://{_jailbreak_host}:{_jailbreak_port}"

    class _StartupLogFilter(logging.Filter):
        def filter(self, record):
            msg = record.getMessage()
            if "Uvicorn running on" in msg:
                return False
            if "Application startup complete" in msg:
                record.msg = f"Application startup complete. Open {_url}"
                record.args = ()
            return True

    logging.getLogger("uvicorn.error").addFilter(_StartupLogFilter())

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


if settings.local_mode:
    _cors_origins = ["*"]
elif settings.cors_origins:
    _cors_origins = settings.cors_origins
else:
    _cors_origins = []

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Session-Token"],
)

app.include_router(router)


if settings.local_mode:
    app.mount("/assets", StaticFiles(directory=str(_STATIC_DIR / "assets")), name="assets")
    app.mount("/icons", StaticFiles(directory=str(_STATIC_DIR / "icons")), name="icons")

    _index_html = (_STATIC_DIR / "index.html").read_text(encoding="utf-8")

    @app.get("/", response_class=HTMLResponse)
    def root():
        return _index_html
else:
    @app.get("/")
    def root():
        info = {"status": "ok", "api": "/api"}
        if not settings.is_production:
            info["docs"] = "/docs"
        return info
