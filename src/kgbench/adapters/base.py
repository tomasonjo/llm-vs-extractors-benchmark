from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass


@dataclass
class Result:
    output: dict | None = None
    raw: str | None = None
    input_tokens: int = 0
    output_tokens: int = 0
    latency_s: float | None = None
    calls: int = 1
    error: str | None = None

    def row(self, doc_id: str) -> dict:
        return {"id": doc_id, **asdict(self)}


def parse_json(raw: str | None) -> dict | None:
    if not raw:
        return None
    s = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip())
    for cand in (s, s[s.find("{"): s.rfind("}") + 1]):
        try:
            v = json.loads(cand)
            return v if isinstance(v, dict) else None
        except (json.JSONDecodeError, ValueError):
            continue
    return None


class Adapter:
    """One extraction call (or call sequence) per document."""

    def __init__(self, cfg: dict):
        self.cfg = cfg

    def extract(self, doc: dict, mode: str) -> Result:
        raise NotImplementedError
