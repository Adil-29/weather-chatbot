import os

import httpx
from ollama import Client, ResponseError

from decorators import retry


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
        """Stream a reply, add its token counts to `usage`, and return the text."""
        parts = []
        try:
            stream = self.client.chat(
                model=self.model, messages=messages, stream=True, format=schema,
                options=None if self.is_cloud else {"num_ctx": 8192},
            )
            for chunk in stream:
                text = chunk.message.content or ""
                parts.append(text)
                if show:
                    print(text, end="", flush=True)
                if chunk.done:
                    usage["input"] += chunk.prompt_eval_count or 0
                    usage["output"] += chunk.eval_count or 0
        except (ResponseError, httpx.TransportError, ConnectionError) as error:
            status = getattr(error, "status_code", None)
            permanent = status is not None and 400 <= status < 500 and status != 429
            # Never retry once text is on screen, or it would print twice.
            if permanent or (show and any(parts)):
                raise
            raise TransientError(error) from error
        if show:
            print()
        return "".join(parts)

    def cost(self, usage):
        return (usage["input"] * self.price_in + usage["output"] * self.price_out) / 1_000_000
