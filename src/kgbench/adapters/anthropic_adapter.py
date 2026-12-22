from __future__ import annotations

import time

import anthropic

from ..prompts import system_prompt
from ..schema import json_schema
from .base import Adapter, Result, parse_json


EVIDENCE_NOTE = ("\n\nFormat note: where the instructions call for a null `evidence`, "
                 "write an empty string instead.")


def _nullable_enums(node, key=None):
    """Fit the schema to Anthropic's structured-output limits:
    - an enum under a type array is rejected: write it as anyOf(string enum, null)
    - at most 16 union-typed parameters: `evidence` becomes a plain string, "" meaning none
    """
    if isinstance(node, list):
        return [_nullable_enums(x) for x in node]
    if not isinstance(node, dict):
        return node
    if key == "evidence" and isinstance(node.get("type"), list):
        return {**{k: v for k, v in node.items() if k != "type"}, "type": "string"}
    if isinstance(node.get("type"), list) and "enum" in node:
        rest = {k: v for k, v in node.items() if k not in ("type", "enum")}
        return {**rest, "anyOf": [{"type": "string", "enum": [v for v in node["enum"] if v is not None]},
                                  {"type": "null"}]}
    return {k: _nullable_enums(v, k) for k, v in node.items()}


def _empty_evidence_to_null(node):
    if isinstance(node, list):
        return [_empty_evidence_to_null(x) for x in node]
    if isinstance(node, dict):
        return {k: None if k == "evidence" and v == "" else _empty_evidence_to_null(v)
                for k, v in node.items()}
    return node


class AnthropicAdapter(Adapter):
    def __init__(self, cfg: dict):
        super().__init__(cfg)
        self.client = anthropic.Anthropic()

    def extract(self, doc: dict, mode: str) -> Result:
        # structured = "json_schema" constrains output to the schema, but the full benchmark schema
        # compiles to a grammar the API rejects as too large, so the default puts it in the prompt.
        constrained = self.cfg.get("structured", "none") == "json_schema"
        output_config: dict = {}
        if constrained:
            output_config["format"] = {"type": "json_schema", "schema": _nullable_enums(json_schema())}
        if self.cfg.get("effort"):
            output_config["effort"] = self.cfg["effort"]
        t0 = time.perf_counter()
        # Streamed, because documents with many organisations need long answers.
        with self.client.messages.stream(
            model=self.cfg["model"], max_tokens=self.cfg.get("max_tokens", 16000), system=(system_prompt(mode) + EVIDENCE_NOTE if constrained
                    else system_prompt(mode, include_schema=True)),
            messages=[{"role": "user", "content": f"<document>\n{doc['text']}\n</document>"}],
            **({"output_config": output_config} if output_config else {}),
        ) as stream:
            resp = stream.get_final_message()
        latency = time.perf_counter() - t0
        raw = "".join(b.text for b in resp.content if b.type == "text")
        return Result(
            output=_empty_evidence_to_null(parse_json(raw)), raw=raw, latency_s=latency,
            input_tokens=resp.usage.input_tokens, output_tokens=resp.usage.output_tokens,
            error=None if resp.stop_reason == "end_turn" else f"stop_reason={resp.stop_reason}",
        )
