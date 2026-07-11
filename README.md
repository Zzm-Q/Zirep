# Agent 003 — 菲比 AI 助手

> 个人主页 AI 聊天机器人，自研 ReAct 引擎驱动，展示 AI Agent 全栈能力。

**线上地址**：http://121.196.236.128:8000

---

## 项目简介

菲比是嵌入在[周智明个人主页](http://121.196.236.128)的 AI 助手，点击页面上的猫即可对话。

核心技术亮点：
- **自研 ReAct 循环引擎**：从零实现 Thought → Action → Observation → Final，不依赖 LangChain
- **RAG 知识库**：TF-IDF 向量检索，按语义召回项目信息，非全量 JSON 注入
- **SSE 流式输出**：token 级推送 + 思考链可见
- **会话记忆**：多轮对话上下文保持
- **桌宠交互**：菲比自主移动、拖拽、打盹、聊天联动，6 状态机

## 快速启动

```bash
git clone git@github.com:Zzm-Q/Zirep.git
cd Zirep
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp config/api.example.json config/api.json  # 填入 DeepSeek API Key
uvicorn server.main:app --host 0.0.0.0 --port 8000
```

浏览器打开 `http://localhost:8000`

## 项目结构

```
├── agent_core/           # ReAct 引擎 + LLM 客户端 + 工具
│   ├── agent.py          # ReAct 循环（Thought→Action→Observation→Final）
│   ├── brain.py          # DeepSeek API 流式/非流式调用
│   └── tools/            # get_current_time / web_search / fetch_webpage
├── server/               # FastAPI 后端
│   ├── chat_api.py       # /chat/stream — ReAct 流式端点
│   ├── guestbook_api.py  # /guestbook — 留言板 CRUD
│   ├── main.py           # 入口 + 静态文件挂载
│   └── static/widget.html # 个人主页前端（单文件）
├── knowledge/            # RAG 知识库（TF-IDF + 语义检索）
├── config/               # api.example.json 模板
├── assets/gifs/          # 菲比动画
└── requirements.txt
```

## 技术栈

| 层 | 技术 |
|---|------|
| Agent 引擎 | 自研 ReAct（纯 Python） |
| LLM | DeepSeek API（兼容 OpenAI 格式） |
| 后端 | FastAPI + SSE 流式 |
| 知识库 | sklearn TF-IDF + 余弦相似度检索 |
| 前端 | 原生 HTML/CSS/JS（零框架依赖） |
| 工具 | get_current_time / web_search / fetch_webpage |

## API

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/` | 个人主页 |
| POST | `/api/chat/stream` | ReAct 流式聊天（SSE） |
| POST | `/api/chat` | 非流式聊天 |
| GET | `/api/guestbook` | 获取留言 |
| POST | `/api/guestbook` | 提交留言 |

## 部署

### Docker

```bash
docker build -t feibi-agent .
docker run -d -p 8000:8000 -v $(pwd)/config:/app/config feibi-agent
```

### 阿里云 ECS

已在 `121.196.236.128:8000` 运行，通过 Nginx 反代到域名。

## License

MIT
