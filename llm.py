import re
import os

import httpx
from ollama import Client, ResponseError

from decorators import retry
from tools import get_current_datetime


class TransientError(Exception):
    """Worth retrying: network trouble, rate limit or server error."""


class LLM:
    def __init__(self):
        host = os.getenv("OLLAMA_HOST", "https://ollama.com")
        key = os.getenv("OLLAMA_API_KEY")
        self.is_cloud = "ollama.com" in host
        if self.is_cloud and not key:
            raise SystemExit("Set OLLAMA_API_KEY in your .env file.")
        headers = {"Authorization": f"Bearer {key}"} if self.is_cloud else {}
        self.client = Client(host=host, headers=headers, timeout=120)
        self.model = os.getenv("OLLAMA_MODEL", "gpt-oss:20b")
        self.price_in = float(os.getenv("PRICE_INPUT_PER_M", 0)) if self.is_cloud else 0.0
        self.price_out = float(os.getenv("PRICE_OUTPUT_PER_M", 0)) if self.is_cloud else 0.0

    @retry(times=3, delay=2, exceptions=(TransientError,))
    def chat(self, messages, usage, show=False, schema=None):
        """Stream a reply, running any tool the model asks for."""
        messages = list(messages)  # don't change the chat history
        parts = []
        wants_time = re.search(r"\b(date|time|today)\b", messages[-1]["content"].lower())
        try:
            for _ in range(3):  # limit repeated tool calls
                calls, said = [], ""
                stream = self.client.chat(
                    model=self.model, messages=messages, stream=True, format=schema,
                    tools=[get_current_datetime] if schema is None and wants_time else None,
                    options=None if self.is_cloud else {"num_ctx": 8192, "temperature": 0},
                )
                for chunk in stream:
                    text = chunk.message.content or ""
                    said += text
                    parts.append(text)
                    calls += chunk.message.tool_calls or []
                    if show:
                        print(text, end="", flush=True)
                    if chunk.done:
                        usage["input"] += chunk.prompt_eval_count or 0
                        usage["output"] += chunk.eval_count or 0
                if not calls:
                    break
                messages.append({"role": "assistant", "content": said, "tool_calls": calls})
                for call in calls:
                    name = call.function.name
                    result = get_current_datetime() if name == "get_current_datetime" else "Unknown tool"
                    if show:
                        print(f"[tool used: {name}] ", end="", flush=True)
                    messages.append({"role": "tool", "tool_name": name, "content": result})
        except (ResponseError, httpx.TransportError, ConnectionError) as error:
            status = getattr(error, "status_code", None)
            permanent = status is not None and 400 <= status < 500 and status != 429
            if permanent or (show and any(parts)):
                raise
            raise TransientError(error) from error
        if show:
            print()
        return "".join(parts)

    def cost(self, usage):
        return (usage["input"] * self.price_in + usage["output"] * self.price_out) / 1_000_000