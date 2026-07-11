"""Agent 003 — FastAPI server for Feibi chat."""
from __future__ import annotations

import json
import sys
from pathlib import Path

# Ensure project root is on path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from server.chat_api import router as chat_router
from server.guestbook_api import router as guestbook_router

app = FastAPI(title="Feibi Chat API")

# API routes
app.include_router(chat_router, prefix="/api")
app.include_router(guestbook_router, prefix="/api")

# Static files
static_dir = Path(__file__).parent / "static"
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# GIF assets
assets_dir = Path(__file__).resolve().parent.parent / "assets"
app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")


@app.get("/")
def index():
    """Serve the chat widget."""
    widget_html = static_dir / "widget.html"
    if widget_html.exists():
        return HTMLResponse(widget_html.read_text(encoding="utf-8"))
    return HTMLResponse("<h1>Feibi Chat API</h1><p>Visit /static/widget.html</p>")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
