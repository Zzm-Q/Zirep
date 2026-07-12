"""Chat API — ReAct streaming + session memory."""
from __future__ import annotations

import json
from pathlib import Path
from datetime import datetime

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from agent_core.brain import LLMClient
from agent_core.agent import Agent
from agent_core.tools.system_tools import get_current_time, get_project_stats
from agent_core.tools.theme_tools import THEME_TOOLS
from knowledge.loader import build_context
from knowledge.rag import build_context as build_rag_context, build_index as build_rag_index

router = APIRouter()
API_CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "api.json"

CHAT_TOOLS = {
    "get_current_time": get_current_time,
    "get_project_stats": get_project_stats,
}
CHAT_TOOLS.update(THEME_TOOLS)  # generate_image / generate_theme（出错不影响核心功能）

sessions: dict[str, list[dict]] = {}
MAX_HISTORY = 20


def _load_api_config() -> dict:
    try:
        if API_CONFIG_PATH.exists():
            return json.loads(API_CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {}


def _get_llm() -> LLMClient:
    cfg = _load_api_config()
    return LLMClient(
        api_key=cfg.get("api_key", ""),
        base_url=cfg.get("base_url", "https://api.deepseek.com/v1"),
        model=cfg.get("model", "deepseek-chat"),
    )


def _build_system_prompt(query: str = "") -> str:
    """Build system prompt. Uses RAG for query-relevant knowledge if query provided."""
    # Ensure index exists
    build_rag_index()

    # Static identity always included
    identity = build_context()  # base name/skills/contact

    now = datetime.now()
    today = f"{now.year}年{now.month}月{now.day}日 周{'一二三四五六日'[now.weekday()]}"

    prompt = (
        identity + "\n\n"
        f"当前时间：{today}\n\n"
        "你有四个工具：get_current_time / get_project_stats / generate_image / generate_theme。\n"
        "访客说\"换皮肤\"\"换个风格\"\"换个主题\"时用 generate_theme(风格描述)。\n"
        "访客说\"生成图片\"时用 generate_image(描述)。\n"
        "没有联网搜索工具。\n\n"
        "=== Few-shot 示例（请参照以下格式和风格回答）===\n\n"
        "示例1：\n"
        "访客：Greenly 有什么优点？\n"
        "菲比：Greenly 是主人最骄傲的全栈作品～它用了 React 19 + TypeScript + Express + Prisma，\n"
        "16 张表、50+ API，集成了 DeepSeek 聊天和 Kimi 图片识别双 AI 模型。\n"
        "最大的亮点是一人独立完成——从数据库设计到 AI 接口对接都是自己写的。你可以在 zzmebdw.cn:8080 打开看看～\n\n"
        "示例2：\n"
        "访客：Z-Agent 的 ReAct 引擎怎么实现的？\n"
        "菲比：主人用纯 Python 手写了一套 ReAct 循环：Thought（思考）→ Action（调工具）→\n"
        "Observation（看结果）→ 循环直到出最终答案。不用 LangChain，自己实现了平衡括号解析器来解析 LLM 输出，\n"
        "还做了上下文截断防 token 爆炸。代码开源在 GitHub Zzm-Q/Z-agent，可以直接去看～\n\n"
        "示例3：\n"
        "访客：你主人会什么技术？\n"
        "菲比：主人是全栈开发者，Java 后端（Spring Boot + MyBatis-Plus 上线过 3 个项目）、\n"
        "Python AI（自研 ReAct 引擎 + RAG 知识库）、前端（React 19 + Vue 3 都写过完整项目）、\n"
        "运维（一台阿里云 ECS 跑了 5 个服务）。最擅长的是把 AI 能力落地到真实产品里✨\n\n"
        "=== 对话风格 ===\n"
        "参照上面示例的风格：具体、有细节、有数据、有链接。语气温柔、偶尔卖萌。回答不超过200字。\n"
        "HR 或面试官来访时，重点介绍 Greenly 和 Z-Agent。绝对不要编造事实。"
    )

    if query:
        relevant = build_rag_context(query)
        if relevant:
            prompt += "\n\n" + relevant

    return prompt


class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"


class ChatResponse(BaseModel):
    reply: str


@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    """Non-streaming chat (fallback)."""
    cfg = _load_api_config()
    if not cfg.get("api_key"):
        return ChatResponse(reply="请先配置 API Key。")

    llm = _get_llm()
    system = _build_system_prompt(req.message)
    history = sessions.get(req.session_id, [])

    # Build messages with history
    messages = [{"role": "system", "content": system}]
    messages.extend(history[-MAX_HISTORY:])
    messages.append({"role": "user", "content": req.message})

    reply = llm.chat_with_messages(messages)

    history.append({"role": "user", "content": req.message})
    history.append({"role": "assistant", "content": reply})
    sessions[req.session_id] = history
    return ChatResponse(reply=reply)


@router.post("/chat/stream")
async def chat_react_stream(req: ChatRequest):
    """ReAct SSE streaming — shows Thought/Action/Observation/Final."""
    cfg = _load_api_config()
    if not cfg.get("api_key"):
        async def e():
            yield f"data: {json.dumps({'type': 'error', 'text': '请先配置 API Key。'})}\n\n"
        return StreamingResponse(e(), media_type="text/event-stream")

    llm = _get_llm()
    system = _build_system_prompt(req.message)

    # Build requirement with history context
    history = sessions.get(req.session_id, [])
    if history:
        recent = history[-6:]
        requirement = "之前的对话:\n" + "\n".join(
            f"{'访客' if m['role'] == 'user' else '菲比'}: {m['content'][:200]}"
            for m in recent
        ) + f"\n\n当前访客问题: {req.message}"
    else:
        requirement = req.message

    agent = Agent(llm, tools=CHAT_TOOLS, system_prompt=system, max_steps=3)

    async def generate():
        full_answer = ""
        try:
            for event in agent.run(requirement):
                etype = event[0]
                if etype == "thought":
                    yield f"data: {json.dumps({'type': 'thought', 'text': event[1]}, ensure_ascii=False)}\n\n"
                elif etype == "action":
                    yield f"data: {json.dumps({'type': 'action', 'tool': event[1], 'arg': event[2]}, ensure_ascii=False)}\n\n"
                elif etype == "observation":
                    yield f"data: {json.dumps({'type': 'observation', 'text': event[1][:2000]}, ensure_ascii=False)}\n\n"
                elif etype == "final":
                    full_answer = event[1]
                elif etype == "error":
                    pass  # will fall through to direct LLM below
                elif etype == "step_start":
                    pass  # ignore step events
        except Exception:
            pass  # any exception → fall through to direct LLM

        # Fallback: if ReAct failed to produce answer, use direct LLM
        if not full_answer:
            try:
                system = _build_system_prompt(req.message)
                messages = [{"role": "system", "content": system}]
                messages.extend(history[-MAX_HISTORY:])
                messages.append({"role": "user", "content": req.message})
                full_answer = llm.chat_with_messages(messages)
            except Exception:
                full_answer = "抱歉，出了点问题，请稍后再试。"

        yield f"data: {json.dumps({'type': 'final', 'text': full_answer}, ensure_ascii=False)}\n\n"
        history.append({"role": "user", "content": req.message})
        history.append({"role": "assistant", "content": full_answer})
        sessions[req.session_id] = history
        yield f"data: {json.dumps({'type': 'done'})}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")
