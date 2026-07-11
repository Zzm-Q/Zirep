"""Guestbook API — store and retrieve visitor messages."""
from __future__ import annotations

import json
from datetime import datetime, timezone, timedelta
from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter()

# Store messages in a JSON file
DATA_FILE = Path(__file__).resolve().parent.parent / "output" / "guestbook.json"
DATA_FILE.parent.mkdir(exist_ok=True)

# Beijing timezone
TZ = timezone(timedelta(hours=8))


def _load() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []


def _save(messages: list[dict]):
    DATA_FILE.write_text(
        json.dumps(messages, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )


class GuestbookEntry(BaseModel):
    name: str = Field(default="匿名", max_length=32)
    content: str = Field(..., min_length=1, max_length=500)


class GuestbookResponse(BaseModel):
    id: int
    name: str
    content: str
    time: str


@router.post("/guestbook", response_model=GuestbookResponse)
def submit(entry: GuestbookEntry):
    messages = _load()
    msg = {
        "id": len(messages) + 1,
        "name": entry.name.strip() or "匿名",
        "content": entry.content.strip(),
        "time": datetime.now(TZ).strftime("%Y-%m-%d %H:%M"),
    }
    messages.append(msg)
    _save(messages)
    return GuestbookResponse(**msg)


@router.get("/guestbook", response_model=list[GuestbookResponse])
def list_messages():
    messages = _load()
    # Return newest first, max 50
    return [GuestbookResponse(**m) for m in reversed(messages[-50:])]
