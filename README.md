# Agent 003 — 菲比个人主页 AI 助手

## 当前状态 (2026-07-11)

✅ **已完成：**
- 完整个人主页（Hero / 关于 / 技能 / 项目 / 联系）
- 左上角菲比宠物，随机循环 GIF（idle/push/eating/talk/sleep）
- 循环气泡介绍（"我是菲比啾比~" → "在偷看主人主页🤫" → ...）
- 点击宠物弹出聊天面板
- FastAPI 后端 `/api/chat`（加载个人资料 + LLM 对话）
- 个人资料知识库 `profile/zzm.json`
- 所有工具库 `agent_core/tools/`（11+ 工具：Excel / 代码 / 文件 / 网页 / 时间搜索）

❌ **待完成：**
- 聊天回复慢/不稳定（DeepSeek 超时问题）
- 表格处理不准确（AI 有时不过滤数据）
- 未部署到服务器
- 未接入 RAG（向量知识库）
- GIF 偶现加载失败

## 启动方式

```bash
cd g:\agent_002\agent_003
.venv\Scripts\python.exe -m uvicorn server.main:app --host 0.0.0.0 --port 8000 --reload
```

浏览器打开 http://localhost:8000/

## 项目结构

```
agent_003/
├── server/
│   ├── main.py              # FastAPI 入口
│   ├── chat_api.py          # POST /api/chat
│   └── static/
│       └── widget.html      # 个人主页 + 宠物 + 聊天
├── agent_core/              # AI 引擎（从 zagent_pet 复用）
│   ├── brain.py             # LLM 客户端
│   ├── agent.py             # ReAct 引擎
│   └── tools/               # 工具函数库
├── profile/
│   ├── zzm.json             # 个人档案
│   └── loader.py            # 档案加载器
├── assets/gifs/             # 菲比 GIF 动画
├── config/
│   └── api.json             # API Key 配置
└── requirements.txt
```

## 明天要做的

1. **修复聊天稳定性** — 精简 prompt，加超时兜底
2. **修复表格处理** — execute_python 执行结果验证
3. **部署到服务器** — Docker + Nginx，让网站能访问
4. **RAG 知识库** — 文档向量化，让菲比能"记住"更多
