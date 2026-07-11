"""系统工具 — 时间 / 网络搜索"""
from __future__ import annotations

from datetime import datetime
import requests
import re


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


SYSTEM_TOOLS = {
    "get_current_time": get_current_time,
    "web_search": web_search,
}
