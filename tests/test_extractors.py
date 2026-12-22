"""Hosted-extractor adapters against fake servers that answer in the documented response
shapes. The fakes behave like an ideal span extractor: they return every value the document
states and nothing else. This tests request building, orchestration and parsing, not the
real services."""
import json
import re

import httpx
import pytest

from kgbench.adapters.decisions import DecisionsAdapter
from kgbench.adapters.landmark import LandmarkAdapter
from kgbench.generate import make_dataset
from kgbench.schema import json_schema
from kgbench.score import score_run

DOCS = make_dataset(40, seed=3)
NAME = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")


def stated(leaf):
    return leaf["value"] if leaf["basis"] == "stated" else None


def span_of(text, leaf):
    ev = leaf.get("evidence")
    i = text.find(ev) if ev else -1
    return [i, i + len(ev)] if i >= 0 else None


# ---- Landmark ---------------------------------------------------------------
def landmark_server(doc):
    def bound(leaf):
        v = stated(leaf)
        sp = span_of(doc["text"], leaf) or [0, 0]
        return {"candidates": [{"evidence": {"confidence": 0.9, "start_idx": sp[0], "end_idx": sp[1],
                                             "text": leaf["evidence"]}, "valid": True, "value": v}],
                "confidence": 0.9, "selected": 0, "status": "bound", "value": v}

    def answer(rows):
        # rows: list of {field: leaf}; fields the document does not state are simply null
        return {"type": "list", "status": "bound", "confidence": 0.9,
                "value": [{f: stated(l) for f, l in r.items()} for r in rows],
                "binding": {"status": "bound", "instances": [
                    {"confidence": 0.9, "fields": {f: bound(l) for f, l in r.items() if stated(l) is not None}}
                    for r in rows]}}

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        assert request.headers["authorization"] == "Bearer test-key"
        assert set(body) == {"model", "state", "fields"} and body["state"] == doc["text"]
        for lst in body["fields"].values():
            assert lst["type"] == "list" and lst["items"]["type"] == "struct"
            assert "instructions" not in lst["items"]
            for fname, f in lst["items"]["fields"].items():
                assert NAME.fullmatch(fname) and f["type"] in ("text", "number")
                assert set(f) <= {"type", "instructions", "integer"}
        orgs, execs, acqs = [], [], []
        for o in doc["gold"]["organizations"]:
            orgs.append({"name": o["name"], "industry": o["industry"], "founded_year": o["founded_year"],
                         "employee_count": o["employee_count"], "headquarters_city": o["headquarters"]["city"],
                         "headquarters_country": o["headquarters"]["country"], "parent": o["parent"]})
            execs += [{**e, "organization": o["name"]} for e in o["executives"]]
            acqs += [{**a, "acquirer": o["name"]} for a in o["acquisitions"]]
        return httpx.Response(200, json={
            "id": "x", "model": "landmark-1",
            "answers": {"organizations": answer(orgs), "executives": answer(execs),
                        "acquisitions": answer(acqs)},
            "usage": {"input_tokens": 500, "cached_input_tokens": 100, "output_tokens": 0}})
    return handler


def test_landmark_adapter(monkeypatch):
    monkeypatch.setenv("LANDMARK_API_KEY", "test-key")
    rows = []
    for d in DOCS:
        ad = LandmarkAdapter({"model": "landmark-1"}, transport=httpx.MockTransport(landmark_server(d)))
        r = ad.extract(d, "infer")
        assert r.error is None and r.calls == 1 and r.input_tokens == 400
        rows.append(r.row(d["id"]))
    m = score_run(DOCS, rows, price_in=0.042, price_out=0.0)
    assert m["stated_recall"] == m["normalised_recall"] == 1.0
    assert m["inferred_recall"] == 0 and m["hallucination_rate"] == 0
    assert m["schema_valid_rate"] == 1.0 and m["evidence_verbatim_rate"] == 1.0
    assert m["usd_per_1k_docs"] == pytest.approx(400 * 0.042 / 1e6 * 1000, rel=1e-3)


def test_landmark_reports_http_errors(monkeypatch):
    monkeypatch.setenv("LANDMARK_API_KEY", "test-key")
    t = httpx.MockTransport(lambda req: httpx.Response(402, json={"detail": "models_credits_required"}))
    r = LandmarkAdapter({"model": "landmark-1"}, transport=t).extract(DOCS[0], "infer")
    assert r.output is None and "402" in r.error


# ---- OpenRouter decisions ---------------------------------------------------
def decisions_server(doc, cfg):
    text = doc["text"]
    orgs = {o["name"]["value"]: o for o in doc["gold"]["organizations"]}
    scalar_types = {"extract_text", "extract_number"} if cfg.get("number_type", True) else {"extract_text"}
    dialect = cfg.get("dialect", "openrouter")
    list_type = {"openrouter": "multi_extract_text", "perplexity": "locate", "liquid": "spans"}[dialect]
    if dialect == "perplexity":
        scalar_types = {"locate"}
    elif dialect == "liquid":
        scalar_types = {"text", "number"}

    def scalar(q, leaf):
        v = stated(leaf)
        if dialect == "perplexity":      # scored spans; a weaker distractor must lose
            if v is None:
                return {"type": "locate", "spans": []}
            return {"type": "locate", "spans": [
                {"start": 0, "end": 5, "text": "distractor", "score": 0.2},
                {"start": 0, "end": 5, "text": str(v), "score": 0.9}]}
        if dialect == "liquid":
            if v is None:
                return {"type": q["type"], "number": None, "unit": None, "text": None, "span": None, "found": 0}
            out = {"type": q["type"], "text": str(v), "span": span_of(text, leaf), "found": 0.98}
            if q["type"] == "number":
                out["number"] = float(v)
            return out
        if v is None:
            return {"type": q["type"], "value": None, "p_null": 0.99}
        out = {"type": q["type"], "value": v if q["type"] == "extract_number" else str(v), "p_null": 0.01}
        if span_of(text, leaf):
            out["span"] = span_of(text, leaf)
        return out

    def many(leaves):
        if dialect == "perplexity":
            return {"type": "locate", "spans": [{"start": 0, "end": 1, "text": l["value"], "score": 0.9}
                                                for l in leaves + leaves[:1]]}   # a repeat mention
        if dialect == "liquid":
            return {"type": "spans", "count": len(leaves),
                    "spans": [{"text": l["value"], "span": span_of(text, l), "found": 0.97} for l in leaves]}
        return {"type": "multi_extract_text", "value": [l["value"] for l in leaves],
                "spans": [span_of(text, l) for l in leaves]}

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        assert request.headers["authorization"] == "Bearer test-key"
        assert body["model"] == cfg["model"] and body["state"] == text
        answers = {}
        for key, q in body["questions"].items():
            assert re.fullmatch(r"[A-Za-z0-9_-]{1,64}", key)
            assert set(q) <= {"type", "instructions", "criteria", "max"}
            ins = q["instructions"]
            is_list = key in ("organizations", "executives", "acquisitions")
            if dialect != "openrouter":
                assert "criteria" not in q and q["type"] == (list_type if is_list else q["type"])
                assert q["type"] in scalar_types | {list_type}
            elif q["type"] == "multi_extract_text":
                assert "criteria" not in q
            else:
                assert q["type"] in scalar_types
                assert set(q.get("criteria", {})) <= {"integer", "null_threshold"}
                if cfg.get("null_threshold") is not None:
                    assert q["criteria"]["null_threshold"] == cfg["null_threshold"]
            if key == "organizations":
                answers[key] = many([o["name"] for o in orgs.values()])
                continue
            if key[0] in "ea" and "_" in key and key[1].isdigit():
                fld = key.split("_", 1)[1]
                if key[0] == "e":
                    person, oname = re.match(r'About (.+?) at the organization "(.+?)"', ins).groups()
                    rec = next(e for e in orgs[oname]["executives"] if e["person"]["value"] == person)
                else:
                    target, oname = re.match(r'About the acquisition of "(.+?)" by "(.+?)"', ins).groups()
                    rec = next(a for a in orgs[oname]["acquisitions"] if a["target"]["value"] == target)
                answers[key] = scalar(q, rec[fld])
                continue
            org = orgs[re.match(r'About the organization "(.+?)"', ins).group(1)]
            if key == "executives":
                answers[key] = many([e["person"] for e in org["executives"]])
            elif key == "acquisitions":
                answers[key] = many([a["target"] for a in org["acquisitions"]])
            elif key.startswith("headquarters_"):
                answers[key] = scalar(q, org["headquarters"][key.split("_")[1]])
            else:
                answers[key] = scalar(q, org[key])
        return httpx.Response(200, json={"model": cfg["model"], "answers": answers, "truncated": False,
                                         "usage": {"input_tokens": 300, "output_tokens": 5}})
    return handler


@pytest.mark.parametrize("cfg", [
    {"model": "perplexity/pplx-decider-v1.3:free", "number_type": False},
    {"model": "liquid/d1.2", "null_threshold": 0.5},
    {"model": "cloudflare/clairic"},
    {"model": "pplx-decider-v1.3", "dialect": "perplexity"},
    {"model": "d1.2", "dialect": "liquid"},
])
def test_decisions_adapter(monkeypatch, cfg):
    from kgbench.adapters.decisions import KEYS
    monkeypatch.setenv(KEYS[cfg.get("dialect", "openrouter")], "test-key")
    rows = []
    for d in DOCS:
        ad = DecisionsAdapter(cfg, transport=httpx.MockTransport(decisions_server(d, cfg)))
        r = ad.extract(d, "infer")
        orgs = d["gold"]["organizations"]
        expected = 1 + len(orgs) + sum(bool(o["executives"] or o["acquisitions"]) for o in orgs)
        assert r.error is None and r.calls == expected and r.input_tokens == 300 * expected
        rows.append(r.row(d["id"]))
    m = score_run(DOCS, rows)
    assert m["stated_recall"] == m["normalised_recall"] == 1.0
    assert m["inferred_recall"] == 0 and m["hallucination_rate"] == 0
    assert m["schema_valid_rate"] == 1.0 and m["calls_per_doc"] > 3


def test_decisions_handles_refusals_and_errors(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    d = DOCS[0]

    def refusing(request):
        qs = json.loads(request.content)["questions"]
        if "organizations" in qs:
            return httpx.Response(200, json={"model": "m", "usage": {"input_tokens": 1, "output_tokens": 0},
                                             "answers": {"organizations": {"type": "multi_extract_text",
                                                                           "value": [d["main"]], "spans": [None]}}})
        return httpx.Response(200, json={"model": "m", "usage": {"input_tokens": 1, "output_tokens": 0},
                                         "answers": {k: {"type": "refusal"} for k in qs}})
    r = DecisionsAdapter({"model": "m"}, transport=httpx.MockTransport(refusing)).extract(d, "infer")
    assert r.error is None and len(r.output["organizations"]) == 1
    assert r.output["organizations"][0]["industry"]["value"] is None

    bad = httpx.MockTransport(lambda req: httpx.Response(400, json={"error": {"code": 400, "message": "no"}}))
    r = DecisionsAdapter({"model": "m"}, transport=bad).extract(d, "infer")
    assert r.output is None and "400" in r.error


def test_direct_routes_use_vendor_urls(monkeypatch):
    seen = []

    def handler(request):
        seen.append(str(request.url))
        return httpx.Response(200, json={"model": "m", "answers": {}, "usage": {}})
    for dialect, env in (("perplexity", "PERPLEXITY_API_KEY"), ("liquid", "LIQUID_API_KEY")):
        monkeypatch.setenv(env, "test-key")
        DecisionsAdapter({"model": "m", "dialect": dialect},
                         transport=httpx.MockTransport(handler)).extract(DOCS[0], "infer")
    assert seen == ["https://api.perplexity.ai/v1/decisions", "https://api.liquid.ai/decisions/v1/systemone"]


def test_scaledown_direct_adapter(monkeypatch):
    from kgbench.adapters.scaledown_adapter import ScaleDownAdapter
    monkeypatch.setenv("SCALEDOWN_API_KEY", "test-key")
    rows = []
    for d in DOCS:
        def handler(request, d=d):
            body = json.loads(request.content)
            assert str(request.url) == "https://api.scaledown.ai/v1/chat/completions"
            assert request.headers["x-api-key"] == "test-key" and body["model"] == "extract-1"
            assert body["messages"] == [{"role": "user", "content": d["text"]}]
            props = body["response_format"]["json_schema"]["schema"]["properties"]
            assert set(props) == {"organizations", "executives", "acquisitions"}
            assert all(p["type"] == "array" for p in props.values())
            assert "enum" in props["executives"]["items"]["properties"]["title"]

            def s(leaf):
                v = stated(leaf)
                return None if v is None else str(v)
            orgs, execs, acqs = [], [], []
            for o in d["gold"]["organizations"]:
                name = o["name"]["value"]
                orgs.append({"name": name, "industry": s(o["industry"]), "founded_year": s(o["founded_year"]),
                             "employee_count": s(o["employee_count"]),
                             "headquarters_city": s(o["headquarters"]["city"]),
                             "headquarters_country": s(o["headquarters"]["country"]), "parent": s(o["parent"])})
                execs += [{"person": e["person"]["value"], "organization": name, "title": s(e["title"]),
                           "start_year": s(e["start_year"])} for e in o["executives"]]
                acqs += [{"acquirer": name, "target": a["target"]["value"], "year": s(a["year"]),
                          "price_usd": s(a["price_usd"])} for a in o["acquisitions"]]
            content = {"entities": [], "structured_result": {"organizations": orgs, "executives": execs,
                                                             "acquisitions": acqs}}
            return httpx.Response(200, json={"choices": [{"message": {"content": json.dumps(content)}}],
                                             "usage": {"prompt_tokens": 200, "completion_tokens": 40}})
        r = ScaleDownAdapter({"model": "extract-1"}, transport=httpx.MockTransport(handler)).extract(d, "infer")
        assert r.error is None and r.calls == 1 and r.input_tokens == 200
        rows.append(r.row(d["id"]))
    m = score_run(DOCS, rows)
    assert m["stated_recall"] == m["normalised_recall"] == 1.0
    assert m["inferred_recall"] == 0 and m["hallucination_rate"] == 0 and m["schema_valid_rate"] == 1.0

    bad = httpx.MockTransport(lambda req: httpx.Response(402, json={"error": "Insufficient credits"}))
    r = ScaleDownAdapter({"model": "extract-1"}, transport=bad).extract(DOCS[0], "infer")
    assert r.output is None and "402" in r.error


def test_described_schema_is_same_shape():
    def strip(x):
        if isinstance(x, dict):
            return {k: strip(v) for k, v in x.items() if k != "description"}
        return [strip(v) for v in x] if isinstance(x, list) else x
    assert strip(json_schema(describe=True)) == json_schema()
    assert "description" in json.dumps(json_schema(describe=True))


# ---- local GLiNER-family adapters (pure parsing; models are not loaded) -------
def test_triples_to_records_maps_fields_and_keeps_best_score():
    from kgbench.adapters.assemble import assemble
    from kgbench.adapters.relex_adapter import triples_to_records

    def ent(text, label):
        return {"text": text, "label": label}

    def rel(h, ht, r, t, tt, score=0.9):
        return {"head": {"text": h, "type": ht}, "tail": {"text": t, "type": tt}, "relation": r, "score": score}

    ents = [ent("Veltrix Systems", "organization"), ent("Oranta Labs", "organization"),
            ent("Lone Group", "organization")]
    rels = [
        rel("Veltrix Systems", "organization", "founded in", "1989", "year", 0.6),
        rel("Veltrix Systems", "organization", "founded in", "2001", "year", 0.9),
        rel("Veltrix Systems", "organization", "headquartered in city", "Marton", "city"),
        rel("Dana Whitlow", "person", "executive of", "Veltrix Systems", "organization"),
        rel("Dana Whitlow", "person", "has job title", "chief financial officer", "job title"),
        rel("Dana Whitlow", "person", "started role in", "2019", "year"),
        rel("Veltrix Systems", "organization", "acquired", "Oranta Labs", "organization"),
        rel("Oranta Labs", "organization", "was acquired in year", "2021", "year"),
        rel("Marton", "city", "founded in", "1200", "year"),          # wrong head type: ignored
    ]
    out = assemble(*triples_to_records(ents, rels))
    orgs = {o["name"]["value"]: o for o in out["organizations"]}
    assert set(orgs) == {"Veltrix Systems", "Oranta Labs", "Lone Group"}
    v = orgs["Veltrix Systems"]
    assert v["founded_year"]["value"] == 2001 and v["headquarters"]["city"]["value"] == "Marton"
    assert v["headquarters"]["country"]["value"] is None
    assert [(e["person"]["value"], e["title"]["value"], e["start_year"]["value"])
            for e in v["executives"]] == [("Dana Whitlow", "CFO", 2019)]
    assert [(a["target"]["value"], a["year"]["value"]) for a in v["acquisitions"]] == [("Oranta Labs", 2021)]


def test_gliner2_cell_parsing():
    from kgbench.adapters.gliner2_adapter import GLiNER2Adapter
    text = "Veltrix Systems was founded in 1989."
    assert GLiNER2Adapter._cell(text, None) == {"value": None, "evidence": None}
    assert GLiNER2Adapter._cell(text, {"text": "1989", "start": 31, "end": 35}) == {"value": "1989", "evidence": "1989"}
    assert GLiNER2Adapter._cell(text, {"text": "CEO", "confidence": 0.9}) == {"value": "CEO", "evidence": None}


def test_all_configured_models_have_a_known_adapter():
    import tomllib
    from pathlib import Path
    cfg = tomllib.loads((Path(__file__).parent.parent / "models.toml").read_text())
    known = {"mock", "anthropic", "openai_compat", "landmark", "decisions", "scaledown", "gliner2", "relex", "gliformer"}
    assert all(isinstance(c, dict) and c.get("adapter") in known and "model" in c for c in cfg.values())
