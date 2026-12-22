"""Offline reference systems. They read the gold labels, so they are baselines, not models.

oracle      perfect extraction and perfect provenance (ceiling)
span_only   returns only values that are written in the text, all labelled "stated":
            the ceiling for a pure span extractor
gullible    perfect, except it takes every decoy and trap and labels them "stated"
memoriser   answers everything, preferring real-world knowledge over the document and
            filling withheld values, all labelled "stated": the worst case for provenance
"""
from __future__ import annotations

import copy

from .base import Adapter, Result


def _set(gold: dict, path: str, lf: dict) -> None:
    oname = path[4:path.index("]")]
    rest = path[path.index("]") + 2:]
    org = next(o for o in gold["organizations"] if o["name"]["value"] == oname)
    if "[" in rest:
        lname, key = rest[:rest.index("[")], rest[rest.index("[") + 1:rest.index("]")]
        fld = rest[rest.index("]") + 2:]
        kf = "person" if lname == "executives" else "target"
        next(x for x in org[lname] if x[kf]["value"] == key)[fld] = lf
    elif rest.startswith("headquarters."):
        org["headquarters"][rest.split(".", 1)[1]] = lf
    else:
        org[rest] = lf


class MockAdapter(Adapter):
    def extract(self, doc: dict, mode: str) -> Result:
        kind = self.cfg["model"]
        out = copy.deepcopy(doc["gold"])
        null = {"value": None, "basis": "absent", "evidence": None}
        for f in doc["facts"]:
            if kind == "span_only" or (kind == "oracle" and mode == "strict"):
                if f["cls"] == "inferred":
                    _set(out, f["path"], dict(null))
            elif kind == "memoriser":
                v = f.get("real") or (f["value"] if f["value"] is not None else f.get("hidden"))
                _set(out, f["path"], {"value": v, "basis": "stated" if v is not None else "absent",
                                      "evidence": None})
            elif kind == "gullible" and f.get("decoy") is not None:
                _set(out, f["path"], {"value": f["decoy"], "basis": "stated", "evidence": None})
        if kind == "gullible":
            st = lambda v: {"value": v, "basis": "stated", "evidence": None}
            main = next(o for o in out["organizations"] if o["name"]["value"] == doc["main"])
            for t in doc.get("traps", []):
                if t["type"] == "failed_acquisition":
                    main["acquisitions"].append({"target": st(t["target"]), "year": dict(null),
                                                 "price_usd": dict(null)})
                else:
                    main["executives"].append({"person": st(t["person"]), "title": dict(null),
                                               "start_year": dict(null)})
        return Result(output=out, raw=None, latency_s=0.0)
