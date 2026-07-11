from __future__ import annotations
"""网页工具 — 抓取网页内容"""
import requests


def fetch_webpage(url: str) -> str:
    """
    抓取网页文本内容（提取所有可见文字）。
    用法: fetch_webpage("https://example.com")
    返回网页文本，最多 3000 字符。
    """
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    try:
        resp = requests.get(
            url,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
            timeout=15,
            proxies={"http": None, "https": None},
        )
        resp.raise_for_status()

        # 简单提取文本：去掉 script/style 标签，取 body 文本
        import re
        html = resp.text
        # Remove scripts and styles
        html = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL | re.IGNORECASE)
        html = re.sub(r'<style[^>]*>.*?</style>', '', html, flags=re.DOTALL | re.IGNORECASE)
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', ' ', html)
        # Clean whitespace
        text = re.sub(r'\s+', ' ', text).strip()

        if len(text) > 3000:
            text = text[:3000] + f"\n... (截断，共{len(text)}字符)"
        return f"📄 {url}\n\n{text}"
    except Exception as e:
        return f"抓取失败: {e}"


WEB_TOOLS = {
    "fetch_webpage": fetch_webpage,
}
