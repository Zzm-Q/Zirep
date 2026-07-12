"""系统工具 — 时间 / 搜索 / 统计"""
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


SYSTEM_TOOLS = {
    "get_current_time": get_current_time,
    "web_search": web_search,
    "get_project_stats": get_project_stats,
}
