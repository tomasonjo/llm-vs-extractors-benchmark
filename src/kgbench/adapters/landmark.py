"""Landbase Landmark-1 (https://landmark.landbase.com/docs), preview API as of 2026-12.

Landmark has no enum or boolean type and cannot nest structs, so the graph is requested as
three lists of flat records in one call and assembled afterwards. The model has no
instruction channel for "stated only" versus "infer", so both run modes send the same request.
"""
from __future__ import annotations

import os
import time

import httpx

from .assemble import INSTRUCTIONS, assemble, cell
from .base import Adapter, Result

URL = "https://api.landbase.com/inference/extractions"
INT_FIELDS = {"founded_year", "employee_count", "start_year", "year", "price_usd"}


def _struct_list(instructions: str, names: list[str]) -> dict:
    fields = {}
    for n in names:
        fields[n] = {"type": "number", "integer": True} if n in INT_FIELDS else {"type": "text"}
        fields[n]["instructions"] = INSTRUCTIONS[n]
    return {"type": "list", "instructions": instructions,
            "items": {"type": "struct", "fields": fields}}


FIELDS = {
    "organizations": _struct_list(
        "One row per organization mentioned, including acquired companies and parent companies.",
        ["name", "industry", "founded_year", "employee_count", "headquarters_city",
         "headquarters_country", "parent"]),
    "executives": _struct_list(
        "One row per executive who currently holds a role at an organization.",
        ["person", "organization", "title", "start_year"]),
    "acquisitions": _struct_list(
        "One row per completed acquisition of one organization by another.",
        ["acquirer", "target", "year", "price_usd"]),
}


def _records(answer: dict | None) -> list[dict]:
    """Rows of a list-of-struct answer as {field: cell(value, evidence)}."""
    if not answer:
        return []
    values = answer.get("value") or []
    instances = (answer.get("binding") or {}).get("instances") or []
    rows = []
    for i, val in enumerate(values):
        if not isinstance(val, dict):
            continue
        bound = (instances[i].get("fields") or {}) if i < len(instances) else {}
        row = {}
        for name, v in val.items():
            b = bound.get(name) or {}
            cands, sel = b.get("candidates") or [], b.get("selected")
            ev = None
            if isinstance(sel, int) and 0 <= sel < len(cands):
                ev = (cands[sel].get("evidence") or {}).get("text")
            row[name] = cell(v, ev)
        rows.append(row)
    return rows


class LandmarkAdapter(Adapter):
    def __init__(self, cfg: dict, transport: httpx.BaseTransport | None = None):
        super().__init__(cfg)
        key = os.environ[cfg.get("api_key_env", "LANDMARK_API_KEY")]
        self.http = httpx.Client(headers={"Authorization": f"Bearer {key}"}, timeout=330,
                                 transport=transport)

    def extract(self, doc: dict, mode: str) -> Result:
        body = {"model": self.cfg["model"], "state": doc["text"], "fields": FIELDS}
        t0 = time.perf_counter()
        for attempt in range(4):
            resp = self.http.post(self.cfg.get("url", URL), json=body)
            retry_after = float(resp.headers.get("Retry-After") or 0)
            # Only a 429 with a positive Retry-After is documented as safe to retry.
            if resp.status_code != 429 or retry_after <= 0 or attempt == 3:
                break
            time.sleep(min(retry_after, 30))
        latency = time.perf_counter() - t0
        if resp.status_code != 200:
            return Result(raw=resp.text, latency_s=latency, calls=attempt + 1,
                          error=f"HTTP {resp.status_code}: {resp.text[:300]}")
        data = resp.json()
        ans = data.get("answers") or {}
        usage = data.get("usage") or {}
        out = assemble(_records(ans.get("organizations")), _records(ans.get("executives")),
                       _records(ans.get("acquisitions")))
        return Result(
            output=out, raw=resp.text, latency_s=latency, calls=attempt + 1,
            input_tokens=(usage.get("input_tokens") or 0) - (usage.get("cached_input_tokens") or 0),
            output_tokens=usage.get("output_tokens") or 0)
