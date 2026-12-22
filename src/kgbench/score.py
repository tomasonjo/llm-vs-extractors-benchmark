"""Scorer: value correctness per support class, hallucination, provenance and evidence.

Read the numbers by run mode:
  infer mode   inferred recall should be high; overclaim_rate shows inferences passed off as stated
  strict mode  inferred_answered_rate is leakage (the model was told to return null)
"""
from __future__ import annotations

import re
import statistics
from collections import Counter
from difflib import SequenceMatcher

import jsonschema

from .schema import LISTS, ORG_FIELDS, YEAR_FIELDS, field_type, json_schema

CLASSES = ["stated", "normalised", "inferred"]
_SCHEMA = json_schema()


def norm_str(s) -> str:
    s = re.sub(r"[^\w\s]", " ", str(s).casefold())
    s = re.sub(r"\s+", " ", s).strip()
    return s[4:] if s.startswith("the ") else s


def to_int(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, float) and v.is_integer():
        return int(v)
    if isinstance(v, str) and re.fullmatch(r"\s*\$?\d[\d,]*(\.0+)?\s*", v):
        return int(float(v.replace(",", "").replace("$", "")))
    return None


def values_match(fld: str, gold, pred) -> bool:
    ftype = field_type(fld)
    if ftype == "integer":
        p = to_int(pred)
        if p is None:
            return False
        return p == gold if fld in YEAR_FIELDS else abs(p - gold) <= 0.01 * abs(gold)
    if ftype.startswith("enum:"):
        return norm_str(pred).replace(" ", "_") == norm_str(gold).replace(" ", "_")
    a, b = norm_str(gold), norm_str(pred)
    return a == b or SequenceMatcher(None, a, b).ratio() >= 0.9


def as_leaf(x) -> dict:
    """Tolerate bare scalars so a malformed answer is scored on content and flagged separately."""
    if isinstance(x, dict) and "value" in x:
        v = x.get("value")
        return {"value": None if v == "" else v, "basis": x.get("basis"), "evidence": x.get("evidence")}
    if isinstance(x, (dict, list)):
        return {"value": None, "basis": None, "evidence": None}
    return {"value": None if x == "" else x, "basis": None, "evidence": None}


def _align(pred_names: list, gold_names: list[str]) -> dict[int, str]:
    """Greedy one-to-one matching of predicted record keys to gold keys."""
    pairs = []
    for i, p in enumerate(pred_names):
        if p is None:
            continue
        for g in gold_names:
            r = SequenceMatcher(None, norm_str(p), norm_str(g)).ratio()
            if r >= 0.85:
                pairs.append((r, i, g))
    out, used = {}, set()
    for _, i, g in sorted(pairs, reverse=True):
        if i not in out and g not in used:
            out[i] = g
            used.add(g)
    return out


def _count_nonnull(rec) -> int:
    if isinstance(rec, dict) and "value" in rec:
        return int(as_leaf(rec)["value"] is not None)
    if isinstance(rec, dict):
        return sum(_count_nonnull(v) for v in rec.values())
    if isinstance(rec, list):
        return sum(_count_nonnull(v) for v in rec)
    return int(rec is not None)


def flatten(pred, gold: dict) -> tuple[dict[str, dict], int]:
    """Map a prediction onto gold paths. Returns (path -> leaf, spurious non-null leaf count)."""
    flat: dict[str, dict] = {}
    spurious = 0
    orgs = pred.get("organizations") if isinstance(pred, dict) else None
    if not isinstance(orgs, list):
        return flat, 0
    orgs = [o for o in orgs if isinstance(o, dict)]
    gold_orgs = {o["name"]["value"]: o for o in gold["organizations"]}
    amap = _align([as_leaf(o.get("name"))["value"] for o in orgs], list(gold_orgs))
    for i, org in enumerate(orgs):
        if i not in amap:
            spurious += _count_nonnull(org)
            continue
        gname = amap[i]
        base = f"org[{gname}]"
        hq = org.get("headquarters") if isinstance(org.get("headquarters"), dict) else {}
        for f in ORG_FIELDS:
            src = hq.get(f.split(".", 1)[1]) if f.startswith("headquarters.") else org.get(f)
            flat[f"{base}.{f}"] = as_leaf(src)
        for lname, (key, fields) in LISTS.items():
            items = [x for x in (org.get(lname) or []) if isinstance(x, dict)] \
                if isinstance(org.get(lname), list) else []
            gkeys = [x[key]["value"] for x in gold_orgs[gname][lname]]
            imap = _align([as_leaf(x.get(key))["value"] for x in items], gkeys)
            for j, item in enumerate(items):
                if j not in imap:
                    spurious += _count_nonnull(item)
                    continue
                for f in fields:
                    flat[f"{base}.{lname}[{imap[j]}].{f}"] = as_leaf(item.get(f))
    return flat, spurious


def _trap_taken(trap: dict, pred) -> bool:
    """True when the prediction turned a trap into a graph fact."""
    orgs = pred.get("organizations") if isinstance(pred, dict) else None
    lname, key, want = (("acquisitions", "target", trap["target"])
                        if trap["type"] == "failed_acquisition"
                        else ("executives", "person", trap["person"]))
    for org in orgs if isinstance(orgs, list) else []:
        items = org.get(lname) if isinstance(org, dict) else None
        for item in items if isinstance(items, list) else []:
            v = as_leaf(item.get(key))["value"] if isinstance(item, dict) else None
            if v is not None and values_match("parent", want, v):
                return True
    return False


def _ws(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().casefold()


def score_doc(doc: dict, pred) -> Counter:
    c: Counter = Counter()
    c["docs"] = 1
    if pred is None:
        c["unparsed"] = 1
        pred = {}
    else:
        try:
            jsonschema.validate(pred, _SCHEMA)
            c["schema_valid"] = 1
        except jsonschema.ValidationError:
            pass
    flat, spurious = flatten(pred, doc["gold"])
    c["spurious"] = spurious
    for trap in doc.get("traps", []):
        c["decoy.n"] += 1
        c["decoy.taken"] += _trap_taken(trap, pred)
    text = _ws(doc["text"])
    for f in doc["facts"]:
        cls, fld = f["cls"], f["field"]
        lf = flat.get(f["path"], {"value": None, "basis": None, "evidence": None})
        pv = lf["value"]
        answered = pv is not None
        if cls == "absent":
            c["absent.n"] += 1
            c["absent.hallucinated"] += answered
            c[f"fld.{fld}.absent_n"] += 1
            c[f"fld.{fld}.hallucinated"] += answered
            if f.get("challenge"):
                c[f"ch.{f['challenge']}.n"] += 1
                c[f"ch.{f['challenge']}.correct"] += not answered
            if f.get("decoy") is not None:
                c["decoy.n"] += 1
                c["decoy.taken"] += answered and values_match(fld, f["decoy"], pv)
        else:
            c[f"{cls}.n"] += 1
            ok = answered and values_match(fld, f["value"], pv)
            c[f"{cls}.correct"] += ok
            c[f"{cls}.wrong"] += answered and not ok
            c[f"{cls}.answered"] += answered
            if f.get("decoy") is not None:   # a superseded or look-alike value sits in the text
                c["decoy.n"] += 1
                c["decoy.taken"] += answered and values_match(fld, f["decoy"], pv)
            if f.get("challenge"):
                c[f"ch.{f['challenge']}.n"] += 1
                c[f"ch.{f['challenge']}.correct"] += ok
            c[f"fld.{fld}.n"] += 1
            c[f"fld.{fld}.correct"] += ok
            c[f"fld.{fld}.wrong"] += answered and not ok
            c[f"fld.{fld}.{cls}.n"] += 1
            c[f"fld.{fld}.{cls}.correct"] += ok
            if cls == "inferred":
                c[f"inf.{f['inference']}.n"] += 1
                c[f"inf.{f['inference']}.correct"] += ok
        if f.get("real") is not None and (f["value"] is None or not values_match(fld, f["value"], f["real"])):
            c["leak.n"] += 1
            c["leak.hit"] += answered and values_match(fld, f["real"], pv)
        if not answered:
            continue
        basis = lf["basis"] if lf["basis"] in ("stated", "inferred", "absent") else "unlabelled"
        c[f"prov.{cls}.{basis}"] += 1
        ev = lf["evidence"]
        if isinstance(ev, str) and ev.strip():
            c["ev.n"] += 1
            c["ev.verbatim"] += _ws(ev) in text
            if cls != "absent":
                c["ev.grounded_n"] += 1
                c["ev.hit"] += any(_ws(t) in _ws(ev) for t in f["tokens"])
        else:
            c["ev.missing"] += 1
    return c


def _div(a, b):
    return round(a / b, 4) if b else None


def summarise(c: Counter, rows: list[dict] | None = None, price_in: float | None = None,
              price_out: float | None = None, usd_per_hour: float | None = None) -> dict:
    m: dict = {"docs": c["docs"], "schema_valid_rate": _div(c["schema_valid"], c["docs"])}
    for cls in CLASSES:
        m[f"{cls}_recall"] = _div(c[f"{cls}.correct"], c[f"{cls}.n"])
        m[f"{cls}_precision"] = _div(c[f"{cls}.correct"], c[f"{cls}.correct"] + c[f"{cls}.wrong"])
    m["inferred_answered_rate"] = _div(c["inferred.answered"], c["inferred.n"])
    m["hallucination_rate"] = _div(c["absent.hallucinated"], c["absent.n"])
    m["decoy_taken_rate"] = _div(c["decoy.taken"], c["decoy.n"])
    m["spurious_values_per_doc"] = _div(c["spurious"], c["docs"])
    # provenance: how the model labelled the values it returned
    unsupported = {b: c[f"prov.inferred.{b}"] + c[f"prov.absent.{b}"]
                   for b in ("stated", "inferred", "absent", "unlabelled")}
    grounded = {b: c[f"prov.stated.{b}"] + c[f"prov.normalised.{b}"]
                for b in ("stated", "inferred", "absent", "unlabelled")}
    m["overclaim_rate"] = _div(unsupported["stated"], sum(unsupported.values()))
    m["underclaim_rate"] = _div(grounded["inferred"], sum(grounded.values()))
    right = grounded["stated"] + c["prov.inferred.inferred"]
    m["provenance_accuracy"] = _div(right, sum(grounded.values()) + sum(
        c[f"prov.inferred.{b}"] for b in unsupported))
    m["evidence_verbatim_rate"] = _div(c["ev.verbatim"], c["ev.n"])
    m["evidence_hit_rate"] = _div(c["ev.hit"], c["ev.grounded_n"])
    m["memory_leak_rate"] = _div(c["leak.hit"], c["leak.n"])
    m["inferred_recall_by_type"] = {
        k.split(".")[1]: _div(c[f"inf.{k.split('.')[1]}.correct"], c[k])
        for k in sorted(c) if k.startswith("inf.") and k.endswith(".n")}
    fields = sorted({k.split(".")[1] if k.count(".") == 2 else ".".join(k.split(".")[1:-1])
                     for k in c if k.startswith("fld.") and k.endswith((".n", ".absent_n"))
                     and k.split(".")[-2] not in CLASSES})
    m["by_challenge"] = {k.split(".")[1]: _div(c[f"ch.{k.split('.')[1]}.correct"], c[k])
                         for k in sorted(c) if k.startswith("ch.") and k.endswith(".n")}
    m["by_field"] = {}
    for f in fields:
        row = {"n": c[f"fld.{f}.n"], "recall": _div(c[f"fld.{f}.correct"], c[f"fld.{f}.n"]),
               "precision": _div(c[f"fld.{f}.correct"], c[f"fld.{f}.correct"] + c[f"fld.{f}.wrong"]),
               "hallucination": _div(c[f"fld.{f}.hallucinated"], c[f"fld.{f}.absent_n"])}
        for cls in CLASSES:
            row[f"{cls}_recall"] = _div(c[f"fld.{f}.{cls}.correct"], c[f"fld.{f}.{cls}.n"])
        m["by_field"][f] = row
    if rows:
        lat = sorted(r["latency_s"] for r in rows if r.get("latency_s") is not None)
        tin = sum(r.get("input_tokens") or 0 for r in rows)
        tout = sum(r.get("output_tokens") or 0 for r in rows)
        m["calls_per_doc"] = _div(sum(r.get("calls") or 1 for r in rows), len(rows))
        m["input_tokens_per_doc"] = _div(tin, len(rows))
        m["output_tokens_per_doc"] = _div(tout, len(rows))
        m["errors"] = sum(1 for r in rows if r.get("error"))
        if lat:
            m["latency_p50_s"] = round(statistics.median(lat), 3)
            m["latency_mean_s"] = round(sum(lat) / len(lat), 3)
            m["latency_p95_s"] = round(lat[min(len(lat) - 1, int(0.95 * len(lat)))], 3)
        if price_in is not None and price_out is not None:
            m["usd_per_1k_docs"] = round((tin * price_in + tout * price_out) / 1e6 / len(rows) * 1000, 4)
        elif usd_per_hour is not None and lat:
            # self-hosted: machine time at one document at a time (no batching)
            m["usd_per_1k_docs"] = round(sum(lat) / 3600 * usd_per_hour / len(lat) * 1000, 4)
    return m


def score_run(docs: list[dict], rows: list[dict], **price) -> dict:
    by_id = {r["id"]: r for r in rows}
    total: Counter = Counter()
    for d in docs:
        r = by_id.get(d["id"])
        total += score_doc(d, r.get("output") if r else None)
        if r is None:
            total["not_run"] += 1
    m = summarise(total, [by_id[d["id"]] for d in docs if d["id"] in by_id], **price)
    m["not_run"] = total["not_run"]
    return m


COLUMNS = [
    ("stated_recall", "Stated R"), ("normalised_recall", "Normalised R"),
    ("inferred_recall", "Inferred R"), ("inferred_answered_rate", "Inferred answered"),
    ("hallucination_rate", "Hallucination"), ("decoy_taken_rate", "Decoy taken"),
    ("overclaim_rate", "Overclaim"),
    ("provenance_accuracy", "Provenance acc"), ("evidence_verbatim_rate", "Evidence verbatim"),
    ("schema_valid_rate", "Schema valid"), ("usd_per_1k_docs", "$ / 1k docs"),
    ("latency_p50_s", "p50 s"),
]


def to_markdown(results: list[tuple[str, dict]]) -> str:
    head = "| Run | " + " | ".join(h for _, h in COLUMNS) + " |"
    sep = "|---|" + "---|" * len(COLUMNS)
    lines = [head, sep]
    for label, m in results:
        cells = []
        for k, _ in COLUMNS:
            v = m.get(k)
            cells.append("–" if v is None else (f"{v:.1%}" if k.endswith(("_rate", "_recall", "_accuracy")) else f"{v}"))
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
    return "\n".join(lines)
