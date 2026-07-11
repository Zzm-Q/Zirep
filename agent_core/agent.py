"""Agent 编排模块 —— 通用 ReAct 循环引擎

ReAct = Reasoning + Acting:
  Thought(思考) → Action(行动) → Observation(观察) → Thought → ... → Final Answer

不绑定任何具体模式。模式由 prompt + tools 定义。
"""

import re
from typing import Callable
from .brain import LLMClient, LLMError
from .za_config import ROOT_DIR

# 默认最大 ReAct 循环步数
MAX_STEPS = 30
# 追加到对话历史的观察结果最大长度（控制上下文膨胀）
MAX_OBS_LENGTH = 2000


class AgentError(Exception):
    """Agent 工作流异常"""
    pass


class Agent:
    """
    通用 ReAct Agent。

    用法:
        from modes.spreadsheet.tools import TOOLS
        prompt = load_prompt("modes/spreadsheet/prompt.txt")
        agent = Agent(llm, tools=TOOLS, system_prompt=prompt)
        for event in agent.run("分析 sales.xlsx"):
            ...
    """

    def __init__(
        self,
        llm: LLMClient,
        tools: dict[str, Callable] = None,
        system_prompt: str = "",
        max_steps: int = MAX_STEPS,
    ):
        self.llm = llm
        self.tools = tools or {}
        self.system_prompt = system_prompt
        self.max_steps = max_steps
        self.history: list[dict] = []  # [{role, content}, ...]

    # ================================================================
    # ReAct 循环（流式）
    # ================================================================
    def run(self, requirement: str):
        """
        执行 ReAct 循环，逐事件 yield。

        yield 事件类型:
          ("step_start", int)         — 第 N 步开始
          ("thought", str)           — 思考内容
          ("action", str, str)        — (工具名, 参数)
          ("observation", str)        — 工具执行结果
          ("final", str)              — 最终答案
          ("error", str)              — 错误
        """
        tools_desc = self._describe_tools()
        conversation = [
            {"role": "system", "content": self._build_full_prompt(tools_desc)},
            {"role": "user", "content": requirement},
        ]

        for step in range(1, self.max_steps + 1):
            yield ("step_start", step)

            # Step 1: 调 LLM → 获取 Thought + Action（或 Final Answer）
            try:
                raw = self.llm.chat_with_messages(conversation)
            except LLMError as e:
                yield ("error", str(e))
                return

            # Step 2: 解析 LLM 输出
            parsed = self._parse_react_output(raw)

            if parsed["type"] == "final":
                yield ("final", parsed["answer"])
                return

            if parsed["type"] == "action":
                thought = parsed["thought"]
                tool_name = parsed["tool"]
                tool_input = parsed["input"]

                yield ("thought", thought)
                yield ("action", tool_name, tool_input)

                # Step 3: 执行工具
                obs = self._execute_tool(tool_name, tool_input)
                yield ("observation", obs)

                # Step 4: 观察结果追加到对话中（截断过长内容，防上下文爆炸）
                conv_obs = obs if len(obs) <= MAX_OBS_LENGTH else obs[:MAX_OBS_LENGTH] + f"\n... (截断，共{len(obs)}字符)"
                conv_raw = raw if len(raw) <= 3000 else raw[:3000] + "\n... (已截断)"
                conversation.append({"role": "assistant", "content": conv_raw})
                conversation.append({"role": "user", "content": f"工具 {tool_name} 的执行结果:\n{conv_obs}\n\n请根据以上结果决定下一步行动。"})

            elif parsed["type"] == "thought_only":
                # LLM 只给了思考没有行动 → 提示继续
                yield ("thought", parsed["thought"])
                conversation.append({"role": "assistant", "content": raw})
                conversation.append({"role": "user", "content": "请根据你的思考，调用一个工具或给出最终答案。"})

        yield ("error", f"达到最大步数限制 ({self.max_steps})，Agent 停止。")

    # ================================================================
    # 同步版（供 QThread 调用，内部收集所有事件）
    # ================================================================
    def run_sync(self, requirement: str) -> tuple[str, list[dict]]:
        """
        同步执行，返回 (final_answer, steps_log)。
        steps_log 是每一步的详细信息列表。
        """
        final = ""
        log = []
        current_step = {}

        for event in self.run(requirement):
            etype = event[0]
            if etype == "step_start":
                if current_step:
                    log.append(current_step)
                current_step = {"step": event[1]}
            elif etype == "thought":
                current_step["thought"] = event[1]
            elif etype == "action":
                current_step["action"] = f"{event[1]}({event[2]})"
            elif etype == "observation":
                current_step["observation"] = event[1]
            elif etype == "final":
                final = event[1]
                current_step["final"] = event[1]
            elif etype == "error":
                current_step["error"] = event[1]
                final = event[1]

        if current_step:
            log.append(current_step)

        return final, log

    # ================================================================
    # 解析 ReAct 格式输出
    # ================================================================
    def _parse_react_output(self, text: str) -> dict:
        """
        解析 LLM 的 ReAct 格式输出。

        支持的格式：
          Thought: ...
          Action: tool_name(args)
          Final Answer: ...

         或者

         思考：...
         行动：tool_name(args)
         最终答案：...

         或者非标准格式（纯中文的思考-行动描述）
        """
        # 1. 查找 Final Answer
        final_patterns = [
            r"Final\s+Answer\s*:\s*(.*)",
            r"最终答案\s*[：:]\s*(.*)",
            r"结论\s*[：:]\s*(.*)",
        ]
        for pat in final_patterns:
            m = re.search(pat, text, re.DOTALL | re.IGNORECASE)
            if m:
                return {"type": "final", "answer": m.group(1).strip()}

        # 2. 查找 Action — 用平衡括号匹配（支持多行参数、路径中的括号）
        tool_call = self._find_tool_call(text)
        if tool_call:
            tool_name, tool_input, start_pos, _ = tool_call
            thought = text[:start_pos].strip()
            if not thought:
                thought = text[:200]  # fallback
            return {
                "type": "action",
                "thought": thought,
                "tool": tool_name,
                "input": tool_input,
            }

        # 3. 没有 Action 也没有 Final → 提取整个输出作为 thought
        return {"type": "thought_only", "thought": text[:500]}

    # ================================================================
    # 工具执行
    # ================================================================
    def _execute_tool(self, name: str, arg: str) -> str:
        """执行工具函数"""
        func = self.tools.get(name)
        if func is None:
            available = ", ".join(self.tools.keys())
            return f"错误：未知工具 '{name}'。可用工具: {available}"

        try:
            if arg:
                result = func(arg)
            else:
                result = func()
            return str(result)
        except Exception as e:
            import traceback
            return f"工具执行异常: {e}\n{traceback.format_exc()[-300:]}"

    # ================================================================
    # 辅助方法
    # ================================================================
    def _find_tool_call(self, text: str):
        """
        在文本中查找 tool_name(args)，使用平衡括号匹配。
        支持参数中包含嵌套括号（如文件路径）和多行代码。

        返回 (tool_name, arg, start_pos, end_pos) 或 None。
        """
        for m in re.finditer(r'(\w+)\(', text):
            name = m.group(1)
            if name not in self.tools:
                continue

            # 平衡括号匹配
            depth = 1
            i = m.end()  # 从 ( 之后开始
            while i < len(text) and depth > 0:
                if text[i] == '(':
                    depth += 1
                elif text[i] == ')':
                    depth -= 1
                i += 1

            if depth != 0:
                continue  # 括号不配对，试下一个

            arg = text[m.end():i - 1].strip()
            # 去掉可能的外层引号
            if (arg.startswith('"') and arg.endswith('"')) or \
               (arg.startswith("'") and arg.endswith("'")):
                arg = arg[1:-1]

            return name, arg, m.start(), i

        return None

    def _describe_tools(self) -> str:
        """生成工具描述（提供给 LLM）"""
        if not self.tools:
            return "（无可用工具）"

        lines = ["可用工具："]
        for name, func in self.tools.items():
            doc = func.__doc__ or "（无描述）"
            # 取 docstring 第一行
            lines.append(f"  {name} — {doc.strip().split(chr(10))[0]}")
        return "\n".join(lines)

    def _build_full_prompt(self, tools_desc: str) -> str:
        """组装完整的 system prompt"""
        react_guide = (
            "请按 ReAct 模式思考和行动：\n"
            "  Thought: 分析当前状态，决定下一步\n"
            "  Action: 调用工具 — tool_name(args)\n"
            "  Observation: （由系统自动填充工具执行结果）\n"
            "  ...\n"
            "  Final Answer: 任务完成后给出最终答案\n\n"
        )
        return react_guide + self.system_prompt + "\n\n" + tools_desc
