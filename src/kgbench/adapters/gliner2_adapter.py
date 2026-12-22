"""Local GLiNER2 / GLiNER 2.5 models (pip install "kgbench[gliner]").

The graph is requested as three flat record types (organization, executive, acquisition) with
GLiNER2's structure extraction and assembled afterwards. Enum fields use the model's `choices`,
which is a classification, so it can return an industry or title the text never names; the
value is still labelled "stated" because the model reports no basis.

Runs on CPU or GPU. Cost is latency times `usd_per_hour` from models.toml.
"""
from __future__ import annotations

import threading
import time

from ..schema import INDUSTRIES, TITLES
from .assemble import INSTRUCTIONS, assemble, cell, chunks, merge
from .base import Adapter, Result

STRUCTURES = {
    "organization": ["name", "industry", "founded_year", "employee_count", "headquarters_city",
                     "headquarters_country", "parent"],
    "executive": ["person", "organization", "title", "start_year"],
    "acquisition": ["acquirer", "target", "year", "price_usd"],
}
ANCHORS = {"organization": "name", "executive": "person", "acquisition": "target"}
CHOICES = {"industry": INDUSTRIES, "title": TITLES}


def _describe(field: str) -> str:
    return INSTRUCTIONS[field].split(" One of:")[0]


class GLiNER2Adapter(Adapter):
    def __init__(self, cfg: dict):
        super().__init__(cfg)
        from gliner2 import AutoExtractor  # heavy import, only when this adapter is used
        self.model = AutoExtractor.from_pretrained(cfg["model"])
        self.lock = threading.Lock()   # one forward pass at a time
        self.schema = self.model.create_schema()
        for name, fields in STRUCTURES.items():
            # record_mode "natural" anchors each record on its key field (GLiNER 2.5 only)
            mode = cfg.get("record_mode")
            b = (self.schema.structure(name, mode=mode, anchor=ANCHORS[name] if mode == "natural" else None)
                 if mode else self.schema.structure(name))
            for f in fields:
                b = b.field(f, dtype="str", choices=CHOICES.get(f), description=_describe(f))

    @staticmethod
    def _cell(text: str, v):
        if v is None:
            return cell()
        if not isinstance(v, dict):
            return cell(v)
        s, e = v.get("start"), v.get("end")
        return cell(v.get("text"), text[s:e] if isinstance(s, int) and isinstance(e, int) else None)

    def extract(self, doc: dict, mode: str) -> Result:
        # The encoder reads a fixed window, so long documents are processed in pieces and merged.
        pieces = chunks(doc["text"], self.cfg.get("chunk_words", 250))
        rows: dict[str, list] = {name: [] for name in STRUCTURES}
        t0 = time.perf_counter()
        for text in pieces:
            with self.lock:
                raw = self.model.extract(text, self.schema, threshold=self.cfg.get("threshold", 0.5),
                                         include_spans=True)
            for name, fields in STRUCTURES.items():
                rows[name] += [{f: self._cell(text, r.get(f)) for f in fields}
                               for r in (raw.get(name) or []) if isinstance(r, dict)]
        latency = time.perf_counter() - t0
        return Result(output=assemble(merge(rows["organization"], "name"), merge(rows["executive"], "person"),
                                      merge(rows["acquisition"], "target")),
                      raw=None, latency_s=latency, calls=len(pieces))
