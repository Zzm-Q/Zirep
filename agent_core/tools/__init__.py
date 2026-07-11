from __future__ import annotations
"""统一工具集 — 汇总所有工具 + 上下文感知加载"""
from pathlib import Path

from .code_tools import CODE_TOOLS
from .file_tools import FILE_TOOLS
from .web_tools import WEB_TOOLS
from .excel_tools import EXCEL_TOOLS
from .system_tools import SYSTEM_TOOLS

# 全量工具（无文件拖入时使用）
ALL_TOOLS = {}
ALL_TOOLS.update(CODE_TOOLS)
ALL_TOOLS.update(FILE_TOOLS)
ALL_TOOLS.update(WEB_TOOLS)
ALL_TOOLS.update(EXCEL_TOOLS)
ALL_TOOLS.update(SYSTEM_TOOLS)


def load_user_tools() -> dict:
    """动态加载 user_tools/ 目录下的工具。每个文件独立加载，失败不影响其他。"""
    user_tools = {}
    user_dir = Path(__file__).parent / "user_tools"
    if not user_dir.is_dir():
        return user_tools

    for py_file in sorted(user_dir.glob("*.py")):
        if py_file.name.startswith("_") or py_file.name == ".gitkeep":
            continue
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location(
                f"user_tool_{py_file.stem}", py_file
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            tools = getattr(module, "TOOLS", {})
            if tools:
                user_tools.update(tools)
        except Exception:
            # 加载失败的工具静默跳过
            pass

    return user_tools


def context_aware_load(file_path: str | None = None) -> dict:
    """
    只加载 AI 自己干不了的工具。
    - 拖了表格 → 只给表格 3 件套 + 时间 + 搜索
    - 拖了代码 → 只给代码工具 + 时间 + 搜索
    - 没拖文件 → 时间 + 搜索（聊天 + 查资料够了）
    """
    tools = dict(SYSTEM_TOOLS)  # get_current_time + web_search 始终加载

    if file_path:
        ext = Path(file_path).suffix.lower()
        if ext in (".xls", ".xlsx", ".csv"):
            tools.update(EXCEL_TOOLS)   # read_excel, execute_python, write_excel
        elif ext == ".py":
            tools.update(CODE_TOOLS)    # extract_code, save_code, read_code

    tools.update(load_user_tools())
    _sync_catalog(tools)  # auto-sync catalog file
    return tools


def _sync_catalog(tools: dict) -> None:
    """Auto-generate tools_catalog.txt from tools dict."""
    lines = []
    for name, func in sorted(tools.items()):
        doc = func.__doc__ or "无描述"
        lines.append(f"{name} — {doc.strip().split(chr(10))[0]}")
    catalog_path = Path(__file__).parent / "tools_catalog.txt"
    catalog_path.write_text("\n".join(lines), encoding="utf-8")


def get_tool_descriptions(tools: dict) -> str:
    """生成工具描述文本（给 LLM 的 prompt）。"""
    lines = ["可用工具："]
    for name, func in tools.items():
        doc = func.__doc__ or "（无描述）"
        first_line = doc.strip().split("\n")[0]
        lines.append(f"  {name} — {first_line}")
    return "\n".join(lines)
