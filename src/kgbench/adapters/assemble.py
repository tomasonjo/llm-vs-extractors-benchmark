"""Turn flat extractor records into the benchmark's nested JSON.

Hosted extractors cannot return the nested schema directly, and most have no enum type, so
their adapters extract flat records and this module assembles them. Every value is labelled
"stated": these models return what they found in the text and have no notion of inference.

Enum handling is deliberately generic (no per-dataset synonym table): a returned string is
accepted when it equals an enum value after normalisation, or when its initials do
("chief executive officer" -> CEO). Anything else is passed through as-is and scored wrong.
"""
from __future__ import annotations

import re
from difflib import SequenceMatcher

from ..schema import ACQ_FIELDS, ENUMS, EXEC_FIELDS, ORG_FIELDS

Cell = dict  # {"value": ..., "evidence": str | None}


def cell(value=None, evidence=None) -> Cell:
    return {"value": value, "evidence": evidence}


def _norm(s) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(s).casefold()).strip()


def to_enum(value, options: list[str]):
    if value is None:
        return None
    n = _norm(value)
    initials = "".join(w[0] for w in n.split())
    for opt in options:
        if n == _norm(opt) or (len(n.split()) > 1 and initials == _norm(opt)):
            return opt
    return value


def coerce(value, ftype: str):
    if value is None or value == "":
        return None
    if ftype == "integer":
        if isinstance(value, bool):
            return None
        if isinstance(value, (int, float)):
            return int(round(value))
        m = re.fullmatch(r"\s*\$?(\d[\d,]*)(\.0+)?\s*", str(value))
        return int(m.group(1).replace(",", "")) if m else value
    if ftype.startswith("enum:"):
        return to_enum(value, ENUMS[ftype[5:]])
    return str(value).strip() or None


def _leaf(c: Cell | None, ftype: str) -> dict:
    v = coerce((c or {}).get("value"), ftype)
    if v is None:
        return {"value": None, "basis": "absent", "evidence": None}
    return {"value": v, "basis": "stated", "evidence": (c or {}).get("evidence")}


def _same(a, b) -> bool:
    return SequenceMatcher(None, _norm(a), _norm(b)).ratio() >= 0.85


def assemble(orgs: list[dict], execs: list[dict], acqs: list[dict]) -> dict:
    """orgs: records keyed by ORG_FIELDS names ("headquarters.city" as "headquarters_city").
    execs: person/title/start_year plus "organization". acqs: target/year/price_usd plus "acquirer".
    Each record maps field -> cell(value, evidence)."""
    out: list[dict] = []

    def find(name, create_from: Cell | None = None):
        if name is None:
            return None
        for o in out:
            if _same(o["name"]["value"], name):
                return o
        if create_from is None:
            return None
        o = {f: _leaf(None, t) for f, t in ORG_FIELDS.items() if "." not in f}
        o["name"] = _leaf(create_from, "string")
        o["headquarters"] = {"city": _leaf(None, "string"), "country": _leaf(None, "string")}
        o["executives"], o["acquisitions"] = [], []
        out.append(o)
        return o

    for rec in orgs:
        name = coerce((rec.get("name") or {}).get("value"), "string")
        if name is None or find(name):
            continue
        o = find(name, rec["name"])
        for f, t in ORG_FIELDS.items():
            if f == "name":
                continue
            if f.startswith("headquarters."):
                o["headquarters"][f.split(".")[1]] = _leaf(rec.get(f.replace(".", "_")), t)
            else:
                o[f] = _leaf(rec.get(f), t)
    for rec, owner_key, lname, fields, key in (
            *((r, "organization", "executives", EXEC_FIELDS, "person") for r in execs),
            *((r, "acquirer", "acquisitions", ACQ_FIELDS, "target") for r in acqs)):
        owner = rec.get(owner_key) or {}
        kv = coerce((rec.get(key) or {}).get("value"), "string")
        oname = coerce(owner.get("value"), "string")
        if kv is None or oname is None:
            continue
        o = find(oname, owner)
        if any(_same(x[key]["value"], kv) for x in o[lname]):
            continue
        o[lname].append({f: _leaf(rec.get(f), t) for f, t in fields.items()})
        if lname == "acquisitions":
            find(kv, rec[key])      # the target is an organisation too
    for o in out:                   # a parent is an organisation too
        if o["parent"]["value"] is not None:
            find(o["parent"]["value"], {"value": o["parent"]["value"], "evidence": o["parent"]["evidence"]})
    order = ["name", "industry", "founded_year", "employee_count", "headquarters", "parent",
             "executives", "acquisitions"]
    return {"organizations": [{k: o[k] for k in order} for o in out]}


def chunks(text: str, max_words: int) -> list[str]:
    """Split a document into pieces of at most about max_words words, on paragraph boundaries
    (and on sentence boundaries inside a paragraph that is itself too long)."""
    parts: list[str] = []
    for par in text.split("\n\n"):
        if len(par.split()) <= max_words:
            parts.append(par)
            continue
        cur: list[str] = []
        for sent in re.split(r"(?<=[.!?]) ", par):
            if cur and len(" ".join(cur + [sent]).split()) > max_words:
                parts.append(" ".join(cur))
                cur = []
            cur.append(sent)
        if cur:
            parts.append(" ".join(cur))
    out: list[str] = []
    for part in parts:
        if out and len((out[-1] + " " + part).split()) <= max_words:
            out[-1] = out[-1] + "\n\n" + part
        else:
            out.append(part)
    return out or [text]


def merge(records: list[dict], key: str) -> list[dict]:
    """Combine records that share a key value (found in different chunks of one document).
    For each field the first non-null cell wins."""
    out: dict[str, dict] = {}
    for rec in records:
        k = (rec.get(key) or {}).get("value")
        if k is None:
            continue
        cur = out.setdefault(_norm(k), dict(rec))
        for f, c in rec.items():
            if (cur.get(f) or {}).get("value") is None and (c or {}).get("value") is not None:
                cur[f] = c
    return list(out.values())


# Plain-language field instructions shared by the extractor adapters.
INSTRUCTIONS = {
    "name": "The organization's name.",
    "industry": "The industry the organization operates in. One of: " + ", ".join(ENUMS["industry"]) + ".",
    "founded_year": "The year the organization was founded.",
    "employee_count": "The total number of people the organization employs.",
    "headquarters_city": "The city where the organization has its headquarters.",
    "headquarters_country": "The country where the organization has its headquarters.",
    "parent": "The name of the company this organization is a subsidiary of.",
    "person": "The executive's full name.",
    "organization": "The organization the executive works for.",
    "title": "The executive's job title. One of: " + ", ".join(ENUMS["title"]) + ".",
    "start_year": "The year the executive started in this job title.",
    "acquirer": "The organization that made the acquisition.",
    "target": "The organization that was acquired.",
    "year": "The year the acquisition happened.",
    "price_usd": "The acquisition price in US dollars, as a plain number.",
}
