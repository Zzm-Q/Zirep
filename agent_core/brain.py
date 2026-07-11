"""大脑模块 —— 封装所有 LLM API 交互（对应 pi-ai 层）"""
import requests
from .za_config import DEFAULT_BASE_URL, DEFAULT_MODEL, TEMPERATURE, TIMEOUT, MAX_RETRIES


class LLMError(Exception):
    """LLM 调用异常"""
    pass


class LLMClient:
    """
    通用 LLM 客户端 —— 不与任何特定 Agent 或 Prompt 绑定。

    用法:
        client = LLMClient(api_key="sk-xxx", base_url="...", model="deepseek-chat")
        reply = client.chat("你是一个助手", "写一个爬虫")
    """

    def __init__(self, api_key: str, base_url: str = None, model: str = None):
        self.api_key = api_key
        self.base_url = (base_url or DEFAULT_BASE_URL).rstrip("/")
        self.model = model or DEFAULT_MODEL

    # ================================================================
    # 非流式调用
    # ================================================================
    def chat(
        self,
        system_prompt: str,
        user_message: str,
        *,
        temperature: float = None,
    ) -> str:
        """
        发送一次对话请求，返回模型完整回复文本。
        失败自动重试 MAX_RETRIES 次，全部失败抛出 LLMError。
        """
        payload = self._build_payload(system_prompt, user_message, temperature)
        return self._post_with_retry(payload)

    # ================================================================
    # 流式调用
    # ================================================================
    def chat_with_messages(self, messages: list, *, temperature: float = None) -> str:
        """
        用完整的 messages 数组调用 LLM（供 ReAct 循环使用）。
        messages 格式: [{"role":"system","content":"..."}, {"role":"user","content":"..."}]

        用法:
            reply = client.chat_with_messages([
                {"role": "system", "content": "你是助手"},
                {"role": "user", "content": "你好"},
                {"role": "assistant", "content": "你好！"},
                {"role": "user", "content": "帮我..."},
            ])
        """
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature if temperature is not None else TEMPERATURE,
        }
        return self._post_with_retry(payload)

    def chat_stream(
        self,
        system_prompt: str,
        user_message: str,
        *,
        temperature: float = None,
    ):
        """
        流式调用 LLM，逐 token yield 返回。
        用法:
            for token in client.chat_stream(prompt, msg):
                print(token, end="", flush=True)
        """
        payload = self._build_payload(system_prompt, user_message, temperature)
        payload["stream"] = True

        headers = self._build_headers()
        last_error = None

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                resp = requests.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=TIMEOUT,
                    proxies={"http": None, "https": None},
                    stream=True,
                )
                resp.raise_for_status()

                for line in resp.iter_lines(decode_unicode=True):
                    if not line or not line.startswith("data: "):
                        continue
                    data_str = line[6:]  # 去掉 "data: "
                    if data_str.strip() == "[DONE]":
                        return
                    try:
                        import json
                        data = json.loads(data_str)
                        delta = data["choices"][0].get("delta", {})
                        content = delta.get("content", "")
                        if content:
                            yield content
                    except (json.JSONDecodeError, KeyError, IndexError):
                        continue
                return  # 正常结束
            except requests.RequestException as e:
                last_error = e
                if attempt == MAX_RETRIES:
                    raise LLMError(
                        f"API 调用失败（重试 {MAX_RETRIES} 次）: {e}"
                    ) from e

        raise LLMError(str(last_error))

    def chat_stream_with_messages(
        self,
        messages: list,
        *,
        temperature: float = None,
    ):
        """
        流式调用 LLM（接受完整 messages 数组），逐 token yield 返回。
        用法:
            for token in client.chat_stream_with_messages([
                {"role":"system","content":"你是助手"},
                {"role":"user","content":"你好"},
            ]):
                print(token, end="", flush=True)
        """
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature if temperature is not None else TEMPERATURE,
            "stream": True,
        }

        headers = self._build_headers()
        last_error = None

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                resp = requests.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=TIMEOUT,
                    proxies={"http": None, "https": None},
                    stream=True,
                )
                resp.raise_for_status()

                for line in resp.iter_lines(decode_unicode=True):
                    if not line or not line.startswith("data: "):
                        continue
                    data_str = line[6:]
                    if data_str.strip() == "[DONE]":
                        return
                    try:
                        import json
                        data = json.loads(data_str)
                        delta = data["choices"][0].get("delta", {})
                        content = delta.get("content", "")
                        if content:
                            yield content
                    except (json.JSONDecodeError, KeyError, IndexError):
                        continue
                return
            except requests.RequestException as e:
                last_error = e
                if attempt == MAX_RETRIES:
                    raise LLMError(
                        f"API 调用失败（重试 {MAX_RETRIES} 次）: {e}"
                    ) from e

        raise LLMError(str(last_error))

    # ================================================================
    # 内部方法
    # ================================================================
    def _build_payload(
        self, system_prompt: str, user_message: str, temperature: float = None
    ) -> dict:
        return {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            "temperature": temperature if temperature is not None else TEMPERATURE,
        }

    def _build_headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def _post_with_retry(self, payload: dict) -> str:
        headers = self._build_headers()
        last_error = None

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                resp = requests.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=TIMEOUT,
                    proxies={"http": None, "https": None},
                )
                resp.raise_for_status()
                return resp.json()["choices"][0]["message"]["content"]
            except requests.RequestException as e:
                last_error = e
                if attempt == MAX_RETRIES:
                    raise LLMError(
                        f"API 调用失败（重试 {MAX_RETRIES} 次）: {e}"
                    ) from e

        raise LLMError(str(last_error))
