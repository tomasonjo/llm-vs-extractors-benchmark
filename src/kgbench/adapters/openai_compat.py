"""Adapter for OpenAI and OpenAI-compatible chat endpoints (DeepSeek, Mistral, Groq, ...)."""
from __future__ import annotations

import os
import time

from openai import OpenAI

from ..prompts import system_prompt
from ..schema import json_schema
from .base import Adapter, Result, parse_json


class OpenAICompatAdapter(Adapter):
    def __init__(self, cfg: dict):
        super().__init__(cfg)
        self.client = OpenAI(api_key=os.environ[cfg["api_key_env"]], base_url=cfg.get("base_url"))
        self.structured = cfg.get("structured", "json_schema")  # json_schema | json_object | none

    def extract(self, doc: dict, mode: str) -> Result:
        # instructions = false: extraction models that take only the document and read their
        # rules from schema descriptions (Schematron). The run mode cannot be expressed to them.
        bare = self.cfg.get("instructions", True) is False
        if bare:
            messages = [{"role": "user", "content": doc["text"]}]
        else:
            messages = [
                {"role": "system",
                 "content": system_prompt(mode, include_schema=self.structured != "json_schema")},
                {"role": "user", "content": f"<document>\n{doc['text']}\n</document>"},
            ]
        kwargs: dict = {"model": self.cfg["model"], "messages": messages}
        if self.cfg.get("temperature") is not None:
            kwargs["temperature"] = self.cfg["temperature"]
        if self.structured == "json_schema":
            kwargs["response_format"] = {"type": "json_schema", "json_schema": {
                "name": "company_graph", "strict": True, "schema": json_schema(describe=bare)}}
        elif self.structured == "json_object":
            kwargs["response_format"] = {"type": "json_object"}
        if self.cfg.get("effort"):
            kwargs["reasoning_effort"] = self.cfg["effort"]
        if self.cfg.get("max_tokens"):      # answer budget; the parameter name differs by provider
            kwargs[self.cfg.get("max_tokens_param", "max_tokens")] = self.cfg["max_tokens"]
        t0 = time.perf_counter()
        resp = self.client.chat.completions.create(**kwargs)
        latency = time.perf_counter() - t0
        choice = resp.choices[0]
        raw = choice.message.content
        if isinstance(raw, list):   # some providers return content parts (thinking + text)
            raw = "".join((getattr(c, "text", None) or (c.get("text") if isinstance(c, dict) else "") or "")
                          for c in raw if (getattr(c, "type", None) or (isinstance(c, dict) and c.get("type"))) == "text")
        return Result(
            output=parse_json(raw), raw=raw, latency_s=latency,
            input_tokens=resp.usage.prompt_tokens, output_tokens=resp.usage.completion_tokens,
            error=None if choice.finish_reason == "stop" else f"finish_reason={choice.finish_reason}",
        )
