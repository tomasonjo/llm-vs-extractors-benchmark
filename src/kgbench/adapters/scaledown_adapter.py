"""ScaleDown Extract called directly (OpenAI-compatible POST /v1/chat/completions).

Unlike the route through OpenRouter, the direct API accepts arrays of objects, so the graph
is one call: three lists of flat records, returned under `structured_result`. Industry and
title are sent as `enum` properties, which ScaleDown routes to its classifier; a classifier
always picks a label, so those two fields can be filled when the text does not support them.
"""
from __future__ import annotations

import json
import os
import time

import httpx

from ..schema import INDUSTRIES, TITLES
from .assemble import INSTRUCTIONS, assemble, cell
from .base import Adapter, Result
from .gliner2_adapter import STRUCTURES

URL = "https://api.scaledown.ai/v1/chat/completions"
ENUMS = {"industry": INDUSTRIES, "title": TITLES}
LISTS = {"organization": "organizations", "executive": "executives", "acquisition": "acquisitions"}
RETRYABLE = {429, 500, 502, 503, 504}


def request_schema(classify: bool) -> dict:
    def prop(f):
        p = {"type": "string", "description": INSTRUCTIONS[f].split(" One of:")[0]}
        if classify and f in ENUMS:
            p["enum"] = ENUMS[f]
        return p
    return {"type": "object", "properties": {
        LISTS[name]: {"type": "array", "items": {"type": "object",
                                                 "properties": {f: prop(f) for f in fields}}}
        for name, fields in STRUCTURES.items()}}


class ScaleDownAdapter(Adapter):
    def __init__(self, cfg: dict, transport: httpx.BaseTransport | None = None):
        super().__init__(cfg)
        key = os.environ[cfg.get("api_key_env", "SCALEDOWN_API_KEY")]
        self.http = httpx.Client(headers={"x-api-key": key}, timeout=120, transport=transport)
        self.schema = request_schema(cfg.get("classify_enums", True))

    @staticmethod
    def _cell(text: str, v):
        if isinstance(v, list):
            v = v[0] if v else None
        if isinstance(v, dict):          # tolerate {text, start, end} entity objects
            v = v.get("text", v.get("value"))
        if v is None or v == "":
            return cell()
        return cell(v, v if isinstance(v, str) and v in text else None)

    def extract(self, doc: dict, mode: str) -> Result:
        text = doc["text"]
        body = {"model": self.cfg["model"], "messages": [{"role": "user", "content": text}],
                "response_format": {"type": "json_schema",
                                    "json_schema": {"name": "company_graph", "schema": self.schema}}}
        if self.cfg.get("threshold") is not None:
            body["threshold"] = self.cfg["threshold"]
        t0 = time.perf_counter()
        calls = 0
        for attempt in range(4):
            resp = self.http.post(self.cfg.get("url", URL), json=body)
            calls += 1
            if resp.status_code not in RETRYABLE or attempt == 3:
                break
            time.sleep(min(float(resp.headers.get("Retry-After") or 2 ** attempt), 30))
        latency = time.perf_counter() - t0
        if resp.status_code != 200:
            return Result(output=None, latency_s=latency, calls=calls,
                          error=f"HTTP {resp.status_code}: {resp.text[:300]}")
        data = resp.json()
        usage = data.get("usage") or {}
        try:
            content = json.loads(data["choices"][0]["message"]["content"])
            sr = content.get("structured_result") or {}
        except (KeyError, IndexError, TypeError, ValueError) as e:
            return Result(output=None, latency_s=latency, calls=calls, error=f"unreadable response: {e}")

        def rows(name):
            return [{f: self._cell(text, r.get(f)) for f in STRUCTURES[name]}
                    for r in (sr.get(LISTS[name]) or []) if isinstance(r, dict)]
        return Result(output=assemble(rows("organization"), rows("executive"), rows("acquisition")),
                      latency_s=latency, calls=calls,
                      input_tokens=usage.get("prompt_tokens") or 0,
                      output_tokens=usage.get("completion_tokens") or 0)
