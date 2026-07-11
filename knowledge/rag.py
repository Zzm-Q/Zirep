"""RAG knowledge base — TF-IDF vector search, zero downloads, works offline."""
from __future__ import annotations

import json
import pickle
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

KNOWLEDGE_DIR = Path(__file__).parent
CACHE_FILE = KNOWLEDGE_DIR / "rag_index.pkl"

_vectorizer = None
_tfidf_matrix = None
_documents: list[str] = []


def _load_documents() -> list[str]:
    """Load and chunk all knowledge documents. Returns list of text chunks."""
    chunks = []
    profile = json.loads((KNOWLEDGE_DIR / "zzm.json").read_text(encoding="utf-8"))

    # Basic identity
    chunks.append(
        f"姓名：{profile['name']}，{profile['title']}，就读于{profile['school']}。"
        f"联系方式：{profile['contact']['email']}，GitHub：{profile['contact']['github']}，主页：{profile['contact']['website']}。"
        f"技能：{', '.join(profile['skills'])}。"
        f"亮点：" + "；".join(profile.get("highlights", []))
    )

    # Projects
    for proj in profile.get("projects", []):
        chunks.append(
            f"项目：{proj['name']}。{proj['desc']}。"
            f"技术栈：{', '.join(proj.get('tech', []))}。"
            f"链接：{proj.get('url', '')}"
        )

    # Extended knowledge
    chunks.append(
        "Greenly 智能植物养护系统：一人全栈开发。前端 React 19 + TypeScript + Vite + Zustand，"
        "后端 Express 4 + Prisma ORM，数据库 SQLite/PostgreSQL。"
        "集成 DeepSeek Chat 流式对话和 Kimi Vision 图片识别双 AI 模型。"
        "功能包括：植物管理、养护任务与计划、论坛社区（发帖/评论/点赞）、"
        "设备管理、签到打卡、成就系统、会员方案、植物百科。"
        "16 张数据表，50+ RESTful API。部署于阿里云 ECS：121.196.236.128:8080。"
        "周智明独立完成全栈开发、数据库设计、API 设计、前端组件、AI 集成、服务器部署。"
    )
    chunks.append(
        "Z-Agent 桌面 AI 助手：周智明自研的四层 AI Agent 架构。"
        "纯 Python 实现，不用 LangChain。核心：ReAct 循环引擎（Thought→Action→Observation→Final）、"
        "动态模式加载器（电子表格+代码生成双模式）、LLM 客户端（DeepSeek/OpenAI 兼容）。"
        "PyQt5 桌面客户端，透明窗口、桌宠动画、拖拽文件交互。PyInstaller 打包 exe。"
        "开源在 GitHub：https://github.com/Zzm-Q/Z-agent。"
    )
    chunks.append(
        "成绩管理系统：Spring Boot 3 + Vue 3 全栈。RBAC 三级权限 + JWT 认证，"
        "7 张 MySQL 表，30+ RESTful API。阿里云 ECS 部署，服务 330+ 学生，4205 条成绩。"
        "技术栈：Java、Spring Boot 3、MyBatis-Plus、Vue 3、Element Plus、MySQL、Docker、Nginx。"
    )
    chunks.append(
        "校园二手交易平台：Spring Boot 2.7 + MyBatis-Plus + Vue 3 全栈。"
        "MySQL 8 全文索引（ngram 中文分词）替代 LIKE 模糊搜索、"
        "JWT + Redis Token 版本号改密踢人、留言树一次 SQL 内存 HashMap 组装防 N+1、"
        "OSS 接口抽象本地存储/阿里云 OSS 切换。"
    )
    return chunks


def build_index(force: bool = False):
    """Build TF-IDF index from knowledge documents."""
    global _vectorizer, _tfidf_matrix, _documents

    if not force and CACHE_FILE.exists():
        try:
            with open(CACHE_FILE, "rb") as f:
                data = pickle.load(f)
                _vectorizer = data["vectorizer"]
                _tfidf_matrix = data["matrix"]
                _documents = data["documents"]
            return len(_documents)
        except Exception:
            pass

    _documents = _load_documents()
    _vectorizer = TfidfVectorizer(max_features=200, ngram_range=(1, 2))
    _tfidf_matrix = _vectorizer.fit_transform(_documents)

    # Cache
    with open(CACHE_FILE, "wb") as f:
        pickle.dump({"vectorizer": _vectorizer, "matrix": _tfidf_matrix, "documents": _documents}, f)

    return len(_documents)


def search(query: str, top_k: int = 4) -> list[str]:
    """Search knowledge base, return top-k relevant chunks."""
    if _vectorizer is None:
        build_index()

    q_vec = _vectorizer.transform([query])
    scores = cosine_similarity(q_vec, _tfidf_matrix)[0]

    # Get top-k indices
    idxs = scores.argsort()[::-1][:min(top_k, len(_documents))]
    return [_documents[i] for i in idxs if scores[i] > 0.01]


def build_context(query: str = "") -> str:
    """Build RAG context for a query."""
    if not query:
        return ""
    chunks = search(query, top_k=3)
    if not chunks:
        return ""
    return "相关知识：\n" + "\n---\n".join(chunks)
