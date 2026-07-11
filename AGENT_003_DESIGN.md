# Agent 003 — 菲比个人主页 AI 助手 设计方案

## 核心场景

访问者在你的个人网站上看到菲比 → 点击聊天 → 菲比自动介绍你：
> "你好呀漂泊者！这里是周智明的主页。他做过成绩管理系统、Z-Agent 桌面 AI 助手..."
> "你想了解他的项目经验还是技能？"

**本质**：菲比 = 你的 AI 化身，替你跟访客对话。

## 与 agent_002 的关键区别

| | agent_002 | agent_003 |
|---|---|---|
| 架构 | PyQt5 单体 | **FastAPI 后端 + 前端嵌入** |
| 运行方式 | 本地桌面 exe | **部署到服务器，Web 访问** |
| 知识 | 无持久知识 | **你的个人资料知识库** |
| 用户 | 你自己 | **网站访客** |
| 分发 | GitHub / exe | **嵌入网页的聊天 Widget** |
| 工具 | 11 个通用工具 | 精简为**介绍类工具** |

## 架构

```
http://121.196.236.128
├── 你的 Vue 个人主页
│   └── 右下角悬浮 "和菲比聊天" 按钮
│       └── iframe 或 Web Component 嵌入
│
└── /api/feibi/chat          ← FastAPI 后端（同服务器或独立）
    ├── POST /chat            ← 聊天接口
    ├── GET  /profile         ← 获取人物资料
    └── WebSocket /ws/chat    ← 流式聊天（可选）

agent_003/
├── server/
│   ├── main.py               ← FastAPI 入口
│   ├── agent/
│   │   ├── brain.py          ← LLM 客户端（从 agent_002 复用）
│   │   ├── agent.py          ← ReAct 引擎（从 agent_002 复用）
│   │   └── tools.py          ← 精简工具集（介绍类）
│   ├── profile/
│   │   ├── builder.py        ← 从网站抓取 + 手动维护个人资料
│   │   └── zzm_profile.json  ← 结构化个人档案
│   ├── chat_api.py           ← /chat 端点
│   └── static/               ← 嵌入网页的聊天 Widget
│
├── desktop/                  ← PyQt5 桌面版（本地调试用）
│   └── pet_window.py
│
├── requirements.txt
└── Dockerfile
```

## 个人资料知识库（zzm_profile.json）

```json
{
  "name": "周智明",
  "title": "全栈开发 / AI Agent 开发者",
  "school": "江西财经大学",
  "skills": ["Java", "Spring Boot", "Vue", "Python", "PyQt5", "AI Agent"],
  "projects": [
    {
      "name": "Z-Agent",
      "desc": "自研四层 AI Agent 架构桌面助手",
      "url": "https://github.com/Zzm-Q/Z-agent",
      "highlights": ["ReAct 循环引擎", "双模式切换", "PyInstaller 打包"]
    },
    {
      "name": "成绩管理系统",
      "desc": "Spring Boot + Vue 全栈管理系统",
      "url": "http://121.196.236.128",
      "highlights": ["RBAC 权限", "330+ 学生使用", "阿里云 ECS 部署"]
    }
  ],
  "contact": {
    "github": "https://github.com/Zzm-Q",
    "email": "xxx@xxx.com"
  }
}
```

## 聊天流程

```
访客: "你主人会什么技术？"
  → FastAPI /chat
  → 加载 zzm_profile.json → 拼入 system prompt
  → LLM 用菲比语气 + 个人资料回答:
  "周智明擅长 Java + Spring Boot 后端开发，也独立做过 PyQt5 桌面应用..."
```

**无需 ReAct 循环**（纯介绍场景），但如果访客要求"帮我写段代码"，走工具调用。

## 嵌入网页方式

### 方案 A：iframe（最简单）
```html
<iframe src="http://121.196.236.128:8000/chat-widget" 
        style="position:fixed; bottom:20px; right:20px; width:380px; height:520px;">
</iframe>
```

### 方案 B：Web Component（更专业）
```html
<feibi-chat></feibi-chat>
<script src="/feibi-widget.js"></script>
```

## 实施计划

### Step 1：新建 agent_003 项目骨架（30 分钟）
```
mkdir agent_003 && cd agent_003
python -m venv .venv
pip install fastapi uvicorn requests
```
- 复制 agent_002 的 `brain.py` + `agent.py`
- 创建 `server/main.py`、`server/profile/`

### Step 2：个人资料构建器（30 分钟）
- 写 `zzm_profile.json`
- 写 `profile/builder.py`：从网站 URL 抓取文本内容（可选）

### Step 3：FastAPI 聊天接口（1 小时）
- `POST /api/chat`：接收 `{"message": "xxx"}`，返回 `{"reply": "xxx"}`
- System prompt：菲比人设 + 个人资料
- 支持流式（SSE）

### Step 4：聊天 Widget 前端（1 小时）
- 单文件 HTML + 原生 JS，零依赖
- 浮在右下角的气泡按钮
- 点击展开聊天窗口
- 发送/接收消息

### Step 5：部署到服务器（30 分钟）
- Dockerfile → 构建镜像
- 服务器 `docker run -d -p 8000:8000 feibi-agent`
- Nginx 反代 `/api/feibi` → `localhost:8000`

### Step 6：桌面端同步（30 分钟）
- PyQt5 桌面端的 AgentWorker 改为调 FastAPI 接口
- 或者保留本地 agent 直接运行

## 与 LEARN_ROADMAP 的关系

agent_003 自然涵盖了：
- **RAG**：个人资料就是结构化知识库，后续可扩展为向量检索
- **Web 部署**：Docker + Nginx + API 设计
- **MCP**：工具可暴露为 MCP 端点

## 预估工作量

| 步骤 | 内容 | 时间 |
|------|------|------|
| S1 | 项目骨架 + 复制核心 | 0.5h |
| S2 | 个人资料 builder | 0.5h |
| S3 | FastAPI 聊天接口 | 1h |
| S4 | 聊天 Widget | 1h |
| S5 | Docker 部署 | 0.5h |
| S6 | 桌面端同步 | 0.5h |
| **合计** | | **~4 小时** |
