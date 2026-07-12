# 周智明

**AI 应用开发实习生** | 2176404170@qq.com | GitHub: Zzm-Q | zzmebdw.cn:8000

江西财经大学 · 软件工程 · 大三 · GPA 3.8/4.0（前 10%）· 可随时到岗 · 实习 6 个月以上

---

## 专业技能

- **AI Agent 开发**：自研 ReAct 引擎，Prompt 工程（Few-shot / CoT），RAG 知识库（TF-IDF + 语义检索），工具调用
- **AIGC**：DeepSeek API（流式/非流式），Kimi Vision，Stable Diffusion + ComfyUI（学习中，已跑通 txt2img 工作流）
- **后端**：Java + Spring Boot 3 + MyBatis-Plus，Python，RESTful API，JWT 鉴权
- **前端**：React 19 + TypeScript + Vite，Vue 3 + Element Plus
- **运维**：阿里云 ECS 一台机器运行 5 个服务，Docker，Nginx，PM2
- **AI 编程**：Claude Code / Cursor 驱动全流程开发，Git，Prompt Engineering

## 项目经历

### Z-Agent — 自研 AI Agent 桌面助手 | Python · ReAct · Prompt 工程

*独立全栈 | GitHub: Zzm-Q/Z-agent*

- 纯 Python 自研 **ReAct 循环引擎**：Thought → Action → Observation → Final，不依赖 LangChain
- 深度 Prompt Engineering：设计分层 system prompt（角色设定 + 工具描述 + 输出格式约束），运用 Few-shot 示例引导 LLM 输出结构化 ReAct 格式
- 封装通用 LLM 客户端：SSE 流式 + 自动重试 + 透明代理，兼容 DeepSeek/OpenAI API
- 11 个工具函数（代码执行 / Excel 处理 / 网页抓取 / 文件操作），Agent 自主决策调用

### 个人 AI 网站 — ReAct Agent 驱动的对话机器人 | FastAPI · RAG

*独立全栈 | zzmebdw.cn:8000*

- 自研 ReAct 引擎驱动 AI 助手对话，集成 **RAG 知识库**（TF-IDF 向量化 + 余弦相似度检索）
- SSE 流式推送 Thought → Action → Observation → Final 完整 Agent 思考链，会话记忆
- **模型服务部署**：FastAPI + Uvicorn 部署于阿里云 ECS，PM2 进程守护

### Greenly 智能植物养护系统 — AI 全栈 Web | React 19 · Express · 双 AI 模型

*独立全栈 | zzmebdw.cn:8080*

- 集成 **DeepSeek Chat**（SSE 流式对话）和 **Kimi Vision**（植物图片识别）双 AI 模型
- Prompt 优化：针对植物养护场景设计专用 system prompt，结构化输出养护建议
- 50+ API，16 张数据表，论坛社区 + 设备管理 + 养护任务系统

## 个人作品

> 我给自己做了一个 AI 个人网站，里面跑着一个基于自研 ReAct 引擎的 AI Agent。它集成了 RAG 知识库、Prompt 工程优化和工具调用能力，你可以直接和它对话来了解我：**http://zzmebdw.cn:8000**

## 关于我

热爱 AI，所有项目都用 Claude Code / Cursor 辅助开发——从需求分析到部署上线。自研过 ReAct 引擎、RAG 知识库、Prompt 工程体系，不是"会用 API"，而是真正理解 Agent 底层原理。喜欢玩游戏（[这里写你玩过的游戏]），对游戏引擎插件开发有学习兴趣，愿意投入时间快速上手 ComfyUI + SD 工作流。
