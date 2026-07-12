"""系统工具 — 时间 / 搜索 / AI 图像生成 / 主题换肤"""
from __future__ import annotations

from datetime import datetime
import requests
import re
import json
import os
from collections import Counter


def get_current_time() -> str:
    """
    获取当前日期和时间。
    用法: get_current_time()
    返回: 格式化的日期时间字符串
    """
    now = datetime.now()
    weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
    wd = weekdays[now.weekday()]
    return f"{now.year}年{now.month}月{now.day}日 {wd} {now.hour:02d}:{now.minute:02d}:{now.second:02d}"


def web_search(query: str) -> str:
    """
    在网络上搜索信息（使用 Bing 搜索引擎）。
    用法: web_search("Python 最新版本")
    返回: 搜索结果摘要
    """
    try:
        url = "https://www.bing.com/search"
        resp = requests.get(
            url,
            params={"q": query, "count": "10"},
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept-Language": "zh-CN,zh;q=0.9",
            },
            timeout=12,
            proxies={"http": None, "https": None},
        )
        resp.raise_for_status()
        html = resp.text

        results = []
        blocks = re.findall(r'<li[^>]*class="b_algo"[^>]*>(.*?)</li>', html, re.DOTALL)
        if not blocks:
            inner = re.search(r'<ol[^>]*id="b_results"[^>]*>(.*?)</ol>', html, re.DOTALL)
            if inner:
                blocks = re.findall(r'<li[^>]*>(.*?)</li>', inner.group(1), re.DOTALL)

        for block in blocks[:5]:
            title_m = re.search(r'<h2[^>]*><a[^>]*>(.*?)</a></h2>', block, re.DOTALL)
            if not title_m:
                title_m = re.search(r'<a[^>]*href="https?://[^"]*"[^>]*>(.*?)</a>', block, re.DOTALL)
            title = re.sub(r'<[^>]+>', '', title_m.group(1) if title_m else '').strip()

            snippet_m = re.search(r'<(?:p|div)[^>]*class="[^"]*b_(?:caption|snippet|line|algoSlug)[^"]*"[^>]*>(.*?)</(?:p|div)>', block, re.DOTALL)
            if not snippet_m:
                snippet_m = re.search(r'<p[^>]*>(.*?)</p>', block, re.DOTALL)
            snippet = re.sub(r'<[^>]+>', '', snippet_m.group(1) if snippet_m else '').strip()
            snippet = re.sub(r'\s+', ' ', snippet)

            if title:
                results.append((title, snippet))

        if not results:
            return f"搜索 '{query}' 没有找到结果。"

        lines = [f"搜索 '{query}' 结果:\n"]
        for i, (title, snippet) in enumerate(results[:5], 1):
            lines.append(f"{i}. {title}")
            if snippet:
                lines.append(f"   {snippet[:250]}")
            lines.append("")

        return "\n".join(lines)
    except Exception as e:
        return f"搜索失败: {e}"


def get_project_stats() -> str:
    """
    获取主人的项目部署统计：服务器状态、项目列表、运行时间。
    用法: get_project_stats()
    返回: 项目统计信息
    """
    return (
        "=== 主人项目部署统计 ===\n\n"
        "服务器：阿里云 ECS，Ubuntu 24.04，2 核 4G，IP 121.196.236.128\n"
        "已运行：自 2025 年 6 月至今，稳定运行超过 380 天\n\n"
        "运行中的 5 个服务：\n"
        "1. 成绩管理系统 — http://zzmebdw.cn（Spring Boot 3 + Vue 3，330+ 用户）\n"
        "2. Greenly 植物养护 — http://zzmebdw.cn:8080（React 19 + Express，50+ API）\n"
        "3. 校园二手交易 — http://zzmebdw.cn:8082（Spring Boot + Vue 3，全文索引）\n"
        "4. 菲比 AI 助手 — http://zzmebdw.cn:8000（FastAPI + 自研 ReAct 引擎）\n"
        "5. MySQL + Redis 数据库服务\n\n"
        "技术亮点：\n"
        "- 一台 2 核 4G 机器跑通全部服务，内存控制在 500MB 以内\n"
        "- 所有前端通过 Nginx 反向代理，PM2 进程守护 + systemd 管理数据库\n"
        "- Java 服务通过 -Xmx200m 限制堆大小，避免 OOM\n"
        "- 域名 zzmebdw.cn 统一入口，按端口分发不同项目"
    )


def generate_image(prompt: str) -> str:
    """
    调用 AI 生成图片（通义万相）。输入描述文本，返回图片 URL。
    用法: generate_image("赛博朋克风格的抽象纹理，深紫色和霓虹蓝色调")
    返回: 图片 URL 或错误信息
    """
    api_key = os.environ.get("DASHSCOPE_API_KEY", "")
    if not api_key:
        return "图片生成功能未配置 API Key。"

    try:
        import dashscope
        from dashscope import ImageSynthesis

        rsp = ImageSynthesis.call(
            model="wanx2.0-t2i-turbo",
            api_key=api_key,
            prompt=prompt[:200],
            n=1,
            size="1024*1024",
        )
        if rsp.status_code == 200 and rsp.output and rsp.output.results:
            url = rsp.output.results[0].url
            return f"图片已生成: {url}"
        return f"图片生成失败: {rsp.message}"
    except Exception as e:
        return f"图片生成异常: {e}"


def _extract_colors_from_url(image_url: str, n: int = 4) -> list[str]:
    """下载图片并提取主色调，返回 n 个 hex 颜色。"""
    try:
        from io import BytesIO
        from PIL import Image

        resp = requests.get(image_url, timeout=15)
        img = Image.open(BytesIO(resp.content)).convert("RGB")
        img = img.resize((200, 200))  # 缩小小图加速

        pixels = list(img.getdata())
        # 过滤太亮/太暗/太灰的像素
        filtered = [(r, g, b) for r, g, b in pixels
                     if 30 < r < 240 and 30 < g < 240 and 30 < b < 240
                     and max(r, g, b) - min(r, g, b) > 30]
        if len(filtered) < 100:
            filtered = pixels

        counter = Counter(filtered)
        top_colors = counter.most_common(n * 3)

        # 从最常见的颜色中选 n 个差异最大的
        selected = []
        for (r, g, b), _ in top_colors:
            hex_color = f"#{r:02x}{g:02x}{b:02x}"
            # 确保和已选颜色有足够差异
            if all(_color_distance(hex_color, s) > 60 for s in selected):
                selected.append(hex_color)
            if len(selected) >= n:
                break

        return selected
    except Exception:
        return ["#1a1a1a", "#333333", "#f5f5f5", "#cccccc"]


def _color_distance(c1: str, c2: str) -> float:
    """两个 hex 颜色之间的欧氏距离。"""
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    return ((r1 - r2) ** 2 + (g1 - g2) ** 2 + (b1 - b2) ** 2) ** 0.5


def generate_theme(style: str) -> str:
    """
    根据风格描述生成网站主题：背景图 + 配色方案。一步完成换肤。
    用法: generate_theme("赛博朋克 霓虹暗色")
    返回: JSON 格式的换肤数据
    """
    image_url = None
    try:
        # 1. 生成背景纹理图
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

    # 2. 从图片提取颜色 or 根据风格推断默认色
    colors = []
    if image_url:
        try:
            colors = _extract_colors_from_url(image_url, 4)
        except Exception:
            pass

    if len(colors) < 3:
        # fallback: 根据关键词推配色
        dark_keywords = ["赛博", "暗", "黑", "dark", "cyberpunk", "忍者", "night", "shadow"]
        light_keywords = ["清新", "白", "亮", "light", "干净", "极简", "minimal"]
        warm_keywords = ["橙", "红", "暖", "warm", "日落", "sunset", "秋"]

        is_dark = any(k in style for k in dark_keywords)
        if is_dark:
            colors = ["#1a1a2e", "#16213e", "#e94560", "#0f3460"]
        elif any(k in style for k in light_keywords):
            colors = ["#f8f9fa", "#e9ecef", "#212529", "#6c757d"]
        elif any(k in style for k in warm_keywords):
            colors = ["#1a120b", "#3c2415", "#d4743c", "#f5e6d3"]
        else:
            colors = ["#1a1a1a", "#2d2d2d", "#f0f0f0", "#666666"]

    bg = colors[0]
    card = colors[1]
    accent = colors[2]
    text = colors[3] if len(colors) > 3 else "#ffffff"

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


SYSTEM_TOOLS = {
    "get_current_time": get_current_time,
    "web_search": web_search,
    "get_project_stats": get_project_stats,
    "generate_image": generate_image,
    "generate_theme": generate_theme,
}
