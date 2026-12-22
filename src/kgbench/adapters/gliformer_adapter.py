"""Local GLiFormer models (Knowledgator), using their structuring head.

Same three flat record types as the GLiNER2 adapter. GLiFormer takes field names only (no
descriptions or choices) and returns plain strings without spans, so a value is given as its
own evidence only when it occurs verbatim in the document.
"""
from __future__ import annotations

import threading
import time

from .assemble import assemble, cell, chunks, merge
from .base import Adapter, Result
from .gliner2_adapter import STRUCTURES

LABELS = {"parent": "parent_company"}   # field name shown to the model, where it differs


class GLiFormerAdapter(Adapter):
    def __init__(self, cfg: dict):
        super().__init__(cfg)
        from gliformer import GLiFormer  # heavy import, only when this adapter is used
        self.model = GLiFormer.from_pretrained(cfg["model"])
        self.lock = threading.Lock()
        self.structures = {n: [LABELS.get(f, f) for f in fs] for n, fs in STRUCTURES.items()}

    def extract(self, doc: dict, mode: str) -> Result:
        pieces = chunks(doc["text"], self.cfg.get("chunk_words", 250))
        got: dict[str, list] = {name: [] for name in STRUCTURES}
        t0 = time.perf_counter()
        for text in pieces:
            with self.lock:
                raw = self.model.structure(text, self.structures, threshold=self.cfg.get("threshold", 0.5))
            for name in STRUCTURES:
                for r in (raw.get(name) or []) if isinstance(raw, dict) else []:
                    if not isinstance(r, dict):
                        continue
                    row = {}
                    for f in STRUCTURES[name]:
                        v = r.get(LABELS.get(f, f))
                        v = v[0] if isinstance(v, list) and v else v
                        row[f] = cell(v, v if isinstance(v, str) and v in text else None)
                    got[name].append(row)
        latency = time.perf_counter() - t0
        return Result(output=assemble(merge(got["organization"], "name"), merge(got["executive"], "person"),
                                      merge(got["acquisition"], "target")),
                      latency_s=latency, calls=len(pieces))
