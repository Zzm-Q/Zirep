"""主题换肤工具 — AI 图像生成 + 配色提取（独立模块，错误不影响核心功能）"""
from __future__ import annotations

import os
import json
from pathlib import Path
from collections import Counter

import requests


# ── 图片生成 ────────────────────────────────────────────────────

def _get_api_key() -> str:
    """获取 API Key，优先环境变量，其次 .env 文件。"""
    for env_name in ("SILICONFLOW_API_KEY", "DASHSCOPE_API_KEY"):
        key = os.environ.get(env_name, "")
        if key:
            return key
    env_path = Path(__file__).resolve().parent.parent.parent / ".env"
    if env_path.exists():
        try:
            for line in env_path.read_text().splitlines():
                line = line.strip()
                if line.startswith("SILICONFLOW_API_KEY=") or line.startswith("DASHSCOPE_API_KEY="):
                    return line.split("=", 1)[1].strip()
        except Exception:
            pass
    return ""


def generate_image(prompt: str) -> str:
    """
    调用 AI 生成图片（硅基流动 SiliconFlow）。输入描述文本，返回图片 URL。
    用法: generate_image("赛博朋克风格的抽象纹理，深紫色和霓虹蓝色调")
    返回: 图片 URL 或错误信息
    """
    api_key = _get_api_key()
    if not api_key:
        return "图片生成功能未配置 API Key。"

    try:
        # SiliconFlow OpenAI-compatible image generation
        resp = requests.post(
            "https://api.siliconflow.cn/v1/images/generations",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "Tongyi-MAI/Z-Image-Turbo",
                "prompt": prompt[:500],
                "n": 1,
                "size": "1024x1024",
            },
            timeout=60,
        )
        if resp.status_code == 200:
            data = resp.json()
            if data.get("data") and len(data["data"]) > 0:
                url = data["data"][0].get("url", "")
                if url:
                    return f"图片已生成: {url}"
        return f"图片生成失败: {resp.text[:200]}"
    except Exception as e:
        return f"图片生成异常: {e}"


# ── 颜色提取 ────────────────────────────────────────────────────

def _extract_colors_from_url(image_url: str, n: int = 4) -> list[str]:
    """下载图片并提取主色调，返回 n 个 hex 颜色。"""
    try:
        from io import BytesIO
        from PIL import Image

        resp = requests.get(image_url, timeout=15)
        img = Image.open(BytesIO(resp.content)).convert("RGB")
        img = img.resize((200, 200))

        pixels = list(img.getdata())
        filtered = [(r, g, b) for r, g, b in pixels
                     if 30 < r < 240 and 30 < g < 240 and 30 < b < 240
                     and max(r, g, b) - min(r, g, b) > 30]
        if len(filtered) < 100:
            filtered = pixels

        counter = Counter(filtered)
        top_colors = counter.most_common(n * 3)

        selected = []
        for (r, g, b), _ in top_colors:
            hex_color = f"#{r:02x}{g:02x}{b:02x}"
            if all(_color_distance(hex_color, s) > 60 for s in selected):
                selected.append(hex_color)
            if len(selected) >= n:
                break

        return selected
    except Exception:
        return ["#1a1a1a", "#333333", "#f5f5f5", "#cccccc"]


def _color_distance(c1: str, c2: str) -> float:
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    return ((r1 - r2) ** 2 + (g1 - g2) ** 2 + (b1 - b2) ** 2) ** 0.5


# ── 主题生成 ────────────────────────────────────────────────────

def generate_theme(style: str) -> str:
    """
    根据风格描述生成网站主题：背景图 + 配色方案。一步完成换肤。
    用法: generate_theme("赛博朋克 霓虹暗色")
    返回: JSON 格式的换肤数据 {style, background, css: {bodyBg, cardBg, accent, textPrimary}}
    """
    image_url = None
    try:
        img_prompt = (
            f"abstract seamless texture pattern, {style} style, "
            "dark background, subtle geometric patterns, very dark, "
            "suitable for website background, minimalist, high quality, 4k"
        )
        img_result = generate_image(img_prompt)
        if "图片已生成:" in img_result:
            image_url = img_result.split(": ", 1)[1].strip()
    except Exception:
        pass

    colors = []
    if image_url:
        try:
            colors = _extract_colors_from_url(image_url, 4)
        except Exception:
            pass

    if len(colors) < 3:
        dark_keywords = ["赛博", "暗", "黑", "dark", "cyberpunk", "忍者", "night", "shadow"]
        if any(k in style for k in dark_keywords):
            colors = ["#1a1a2e", "#16213e", "#e94560", "#0f3460"]
        elif any(k in style for k in ["清新", "白", "亮", "light", "干净", "极简", "minimal"]):
            colors = ["#f8f9fa", "#e9ecef", "#212529", "#6c757d"]
        elif any(k in style for k in ["橙", "红", "暖", "warm", "日落", "sunset", "秋"]):
            colors = ["#1a120b", "#3c2415", "#d4743c", "#f5e6d3"]
        else:
            colors = ["#1a1a1a", "#2d2d2d", "#f0f0f0", "#666666"]

    bg, card, accent, text = colors[0], colors[1], colors[2], colors[3] if len(colors) > 3 else "#ffffff"

    return json.dumps({
        "style": style,
        "background": image_url or "",
        "css": {
            "bodyBg": bg,
            "cardBg": card,
            "accent": accent,
            "textPrimary": text,
        }
    }, ensure_ascii=False)


THEME_TOOLS = {
    "generate_image": generate_image,
    "generate_theme": generate_theme,
}
