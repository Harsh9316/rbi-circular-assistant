"""Model clients. The agent speaks Anthropic-style messages; this module adds a client for any
OpenAI-compatible chat-completions API (Groq, Together, OpenRouter, Ollama, etc.) that converts
messages, tools and responses to and from that shape, so the agent code does not change."""
from __future__ import annotations
import json
import os
import re
import time
from types import SimpleNamespace as NS

from . import config


def to_openai_messages(system: str, messages: list) -> list:
    out = [{"role": "system", "content": system}]
    for m in messages:
        c = m["content"]
        if isinstance(c, str):
            out.append({"role": m["role"], "content": c})
            continue
        if m["role"] == "assistant":
            text = "\n".join(b["text"] for b in c if b["type"] == "text")
            calls = [{"id": b["id"], "type": "function",
                      "function": {"name": b["name"], "arguments": json.dumps(b["input"])}}
                     for b in c if b["type"] == "tool_use"]
            msg = {"role": "assistant", "content": text or None}
            if calls:
                msg["tool_calls"] = calls
            out.append(msg)
        else:  # user turn made of tool_result blocks
            for b in c:
                if b["type"] == "tool_result":
                    out.append({"role": "tool", "tool_call_id": b["tool_use_id"], "content": b["content"]})
                elif b["type"] == "text":
                    out.append({"role": "user", "content": b["text"]})
    return out


def to_openai_tools(tools: list) -> list:
    return [{"type": "function", "function": {"name": t["name"], "description": t["description"],
                                              "parameters": t["input_schema"]}} for t in tools]


def from_openai_response(data: dict):
    msg = data["choices"][0]["message"]
    blocks = []
    if msg.get("content"):
        blocks.append(NS(type="text", text=msg["content"]))
    for tc in msg.get("tool_calls") or []:
        raw = tc["function"].get("arguments") or "{}"
        try:
            args = json.loads(raw)
        except json.JSONDecodeError:
            # Small/open models sometimes emit broken JSON. Surface it as an argument the tool
            # validator rejects, so the model gets an error and can retry (and we can log it).
            args = {"_malformed_arguments": raw[:200]}
        blocks.append(NS(type="tool_use", id=tc["id"], name=tc["function"]["name"], input=args))
    u = data.get("usage") or {}
    return NS(content=blocks,
              usage=NS(input_tokens=u.get("prompt_tokens", 0), output_tokens=u.get("completion_tokens", 0)))


class OpenAICompatClient:
    def __init__(self, base_url: str, model: str, api_key_env: str, timeout: float = 60.0):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.key = os.getenv(api_key_env)
        if not self.key:
            raise RuntimeError(f"Set {api_key_env} in your environment (do not hard-code the key).")

    def create(self, system, messages, tools, max_retries: int = 6):
        import httpx
        body = {"model": self.model, "max_tokens": config.MAX_OUT_TOKENS, "temperature": 0,
                "messages": to_openai_messages(system, messages), "tools": to_openai_tools(tools)}
        for attempt in range(max_retries + 1):
            r = httpx.post(f"{self.base_url}/chat/completions",
                           headers={"Authorization": f"Bearer {self.key}"}, json=body, timeout=self.timeout)
            if r.status_code == 429 and attempt < max_retries:
                # Free tiers cap tokens per minute. Wait as long as the provider says, then retry.
                m = re.search(r"try again in ([\d.]+)s", r.text)
                time.sleep((float(m.group(1)) if m else 5.0) + 0.5)
                continue
            if r.status_code >= 400:
                # Keep the provider's own message (e.g. unknown model, rate limit, bad key).
                raise RuntimeError(f"{r.status_code} from {self.base_url} using model '{self.model}': {r.text[:300]}")
            return from_openai_response(r.json())


def make_client():
    """RBI_PROVIDER=anthropic (default) or openai_compat. For openai_compat set RBI_BASE_URL,
    RBI_MODEL and RBI_API_KEY_ENV (the NAME of the env var that holds the key)."""
    if config.PROVIDER == "openai_compat":
        return OpenAICompatClient(config.BASE_URL, config.MODEL, config.API_KEY_ENV)
    from .agent import ClaudeClient
    return ClaudeClient()
