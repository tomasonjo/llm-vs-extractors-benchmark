"""Flat "decision" extractors: Perplexity Decider, Liquid d1.2, Cloudflare Clairic, ScaleDown.

Three routes speak the same envelope ({model, state, questions} -> {answers, usage}) but differ
in question and answer types, chosen with `dialect` in models.toml:
  openrouter  OpenRouter's Decisions API (extract_text / extract_number / multi_extract_text)
  perplexity  Perplexity's own API: only `locate`, which returns scored spans. A scalar takes
              the best-scoring span, a list takes all of them (above `min_score`, default 0)
  liquid      Liquid's own API: `text`, `number` and `spans`; the model nulls anything it
              rates below 0.5 "found"

These models answer scalar questions and flat lists only, so the nested graph takes several
calls per document:
  1. list the organizations
  2. per organization: its scalar fields, plus the names of its executives and acquisitions
  3. per organization with executives or acquisitions: their fields

`calls` and token usage are summed over all of them, so cost per document is comparable with
single-call models. The models take no "stated only" versus "infer" instruction, so both run
modes send the same requests.

Per-model differences (set in models.toml):
  number_type     false for models with no extract_number (Decider, ScaleDown): numbers are then
                  requested as text and only parse when the text is a bare number
  null_threshold  Liquid requires one on scalar questions; lists never take one
"""
from __future__ import annotations

import os
import time

import httpx

from .assemble import INSTRUCTIONS, assemble, cell
from .base import Adapter, Result

URLS = {"openrouter": "https://openrouter.ai/api/v1/decisions",
        "perplexity": "https://api.perplexity.ai/v1/decisions",
        "liquid": "https://api.liquid.ai/decisions/v1/systemone"}
KEYS = {"openrouter": "OPENROUTER_API_KEY", "perplexity": "PERPLEXITY_API_KEY",
        "liquid": "LIQUID_API_KEY"}
ORG_SCALARS = ["industry", "founded_year", "employee_count", "headquarters_city",
               "headquarters_country", "parent"]
NUMERIC = {"founded_year", "employee_count", "start_year", "year", "price_usd"}
RETRYABLE = {429, 502, 503, 529}


class DecisionsAdapter(Adapter):
    def __init__(self, cfg: dict, transport: httpx.BaseTransport | None = None):
        super().__init__(cfg)
        self.dialect = cfg.get("dialect", "openrouter")
        if self.dialect not in URLS:
            raise ValueError(f"unknown decisions dialect {self.dialect!r}")
        key = os.environ[cfg.get("api_key_env", KEYS[self.dialect])]
        self.http = httpx.Client(headers={"Authorization": f"Bearer {key}"}, timeout=120,
                                 transport=transport)

    # ---- request building --------------------------------------------------
    def _scalar(self, field: str, instructions: str) -> dict:
        if self.dialect == "perplexity":
            return {"type": "locate", "instructions": instructions}
        if self.dialect == "liquid":
            return {"type": "number" if field in NUMERIC else "text", "instructions": instructions}
        numeric = field in NUMERIC and self.cfg.get("number_type", True)
        q: dict = {"type": "extract_number" if numeric else "extract_text", "instructions": instructions}
        criteria: dict = {"integer": True} if numeric else {}
        if self.cfg.get("null_threshold") is not None:
            criteria["null_threshold"] = self.cfg["null_threshold"]
        if criteria:
            q["criteria"] = criteria
        return q

    def _list(self, instructions: str) -> dict:
        if self.dialect == "perplexity":
            return {"type": "locate", "instructions": instructions}
        if self.dialect == "liquid":
            return {"type": "spans", "instructions": instructions, "max": self.cfg.get("max_items", 32)}
        return {"type": "multi_extract_text", "instructions": instructions}

    # ---- transport ---------------------------------------------------------
    def _ask(self, text: str, questions: dict, tally: dict) -> dict:
        body = {"model": self.cfg["model"], "state": text, "questions": questions}
        for attempt in range(4):
            resp = self.http.post(self.cfg.get("url", URLS[self.dialect]), json=body)
            tally["calls"] += 1
            if resp.status_code not in RETRYABLE or attempt == 3:
                break
            time.sleep(min(float(resp.headers.get("Retry-After") or 2 ** attempt), 30))
        if resp.status_code != 200:
            raise RuntimeError(f"HTTP {resp.status_code}: {resp.text[:300]}")
        data = resp.json()
        usage = data.get("usage") or {}
        tally["in"] += usage.get("input_tokens") or 0
        tally["out"] += usage.get("output_tokens") or 0
        tally["truncated"] |= bool(data.get("truncated"))
        return data.get("answers") or {}

    @staticmethod
    def _slice(text: str, span):
        return text[span[0]:span[1]] if isinstance(span, list) and len(span) == 2 else None

    def _located(self, ans) -> list[dict]:
        """Perplexity locate spans above min_score, in document order."""
        if not isinstance(ans, dict):
            return []
        lo = self.cfg.get("min_score", 0.0)
        return [s for s in ans.get("spans") or []
                if isinstance(s, dict) and s.get("text") and (s.get("score") or 0.0) >= lo]

    def _one(self, text: str, ans: dict | None):
        """A scalar answer as cell(value, evidence). Refusals and missing keys are null."""
        if self.dialect == "perplexity":
            spans = self._located(ans)
            if not spans:
                return cell()
            best = max(spans, key=lambda s: s.get("score") or 0.0)
            return cell(best["text"], best["text"])
        if self.dialect == "liquid":
            if not isinstance(ans, dict):
                return cell()
            value = ans.get("number") if ans.get("type") == "number" or "number" in ans else None
            if value is None:
                value = ans.get("text")   # found but not parseable: keep what was written
            elif isinstance(value, float) and value.is_integer():
                value = int(value)
            return cell(value, self._slice(text, ans.get("span")) or ans.get("text")) if value is not None else cell()
        if not isinstance(ans, dict) or ans.get("value") is None or isinstance(ans["value"], list):
            return cell()
        span = ans.get("span")
        ev = text[span[0]:span[1]] if isinstance(span, list) and len(span) == 2 else None
        return cell(ans["value"], ev)

    def _many(self, text: str, ans: dict | None) -> list:
        if self.dialect in ("perplexity", "liquid"):
            items = (self._located(ans) if self.dialect == "perplexity" else
                     [s for s in (ans or {}).get("spans") or [] if isinstance(s, dict) and s.get("text")]
                     if isinstance(ans, dict) else [])
            out, seen = [], set()
            for s in items:
                if s["text"].casefold() not in seen:
                    seen.add(s["text"].casefold())
                    out.append(cell(s["text"], s["text"]))
            return out
        if not isinstance(ans, dict) or not isinstance(ans.get("value"), list):
            return []
        spans = ans.get("spans") or []
        out, seen = [], set()
        for i, v in enumerate(ans["value"]):
            if v is None or str(v).casefold() in seen:
                continue
            seen.add(str(v).casefold())
            sp = spans[i] if i < len(spans) else None
            out.append(cell(v, text[sp[0]:sp[1]] if isinstance(sp, list) and len(sp) == 2 else None))
        return out

    # ---- extraction --------------------------------------------------------
    def extract(self, doc: dict, mode: str) -> Result:
        text = doc["text"]
        tally = {"calls": 0, "in": 0, "out": 0, "truncated": False}
        t0 = time.perf_counter()
        orgs, execs, acqs = [], [], []
        try:
            a = self._ask(text, {"organizations": self._list(
                "The names of all organizations mentioned, including acquired companies "
                "and parent companies.")}, tally)
            for name in self._many(text, a.get("organizations")):
                about = f'About the organization "{name["value"]}": '
                qs = {f: self._scalar(f, about + INSTRUCTIONS[f]) for f in ORG_SCALARS}
                qs["executives"] = self._list(
                    about + "the full names of the executives who currently hold a role there.")
                qs["acquisitions"] = self._list(
                    about + "the names of the companies it has acquired.")
                a = self._ask(text, qs, tally)
                orgs.append({"name": name, **{f: self._one(text, a.get(f)) for f in ORG_SCALARS}})
                people = self._many(text, a.get("executives"))
                targets = self._many(text, a.get("acquisitions"))
                qs = {}
                for i, p in enumerate(people):
                    who = f'About {p["value"]} at the organization "{name["value"]}": '
                    qs[f"e{i}_title"] = self._scalar("title", who + INSTRUCTIONS["title"])
                    qs[f"e{i}_start_year"] = self._scalar("start_year", who + INSTRUCTIONS["start_year"])
                for i, t in enumerate(targets):
                    deal = f'About the acquisition of "{t["value"]}" by "{name["value"]}": '
                    qs[f"a{i}_year"] = self._scalar("year", deal + INSTRUCTIONS["year"])
                    qs[f"a{i}_price_usd"] = self._scalar("price_usd", deal + INSTRUCTIONS["price_usd"])
                if not qs:
                    continue
                a = self._ask(text, qs, tally)
                for i, p in enumerate(people):
                    execs.append({"person": p, "organization": name,
                                  "title": self._one(text, a.get(f"e{i}_title")),
                                  "start_year": self._one(text, a.get(f"e{i}_start_year"))})
                for i, t in enumerate(targets):
                    acqs.append({"target": t, "acquirer": name,
                                 "year": self._one(text, a.get(f"a{i}_year")),
                                 "price_usd": self._one(text, a.get(f"a{i}_price_usd"))})
            error = "provider truncated the document" if tally["truncated"] else None
        except RuntimeError as e:
            error = str(e)
        return Result(output=assemble(orgs, execs, acqs) if not error or orgs else None,
                      latency_s=time.perf_counter() - t0, calls=tally["calls"],
                      input_tokens=tally["in"], output_tokens=tally["out"], error=error)
