from __future__ import annotations
"""工具集 — 仅保留聊天 Agent 所需工具"""
from .system_tools import SYSTEM_TOOLS
from .web_tools import WEB_TOOLS

ALL_TOOLS = {}
ALL_TOOLS.update(SYSTEM_TOOLS)
ALL_TOOLS.update(WEB_TOOLS)
