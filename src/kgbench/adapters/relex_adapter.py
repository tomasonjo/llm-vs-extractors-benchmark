"""Local joint entity + relation models from the `gliner` package (GLiNER-Relex).

These return typed entities and (head, relation, tail) triples, not records. The adapter asks
for a fixed set of entity and relation labels and maps each triple onto one field of the
graph schema. It does no joining of its own: a city's country is not copied to the
organization headquartered there, because that would be the adapter inferring, not the model.
"""
from __future__ import annotations

import threading
import time

from .assemble import assemble, cell, chunks, merge
from .base import Adapter, Result

ENTITIES = ["organization", "person", "city", "country", "year", "job title", "industry",
            "number of employees", "amount of money"]
# relation label -> (required head type, organization field set from the tail)
ORG_RELATIONS = {
    "founded in": "founded_year",
    "operates in industry": "industry",
    "has number of employees": "employee_count",
    "headquartered in city": "headquarters_city",
    "headquartered in country": "headquarters_country",
    "subsidiary of": "parent",
}
PERSON_RELATIONS = {"has job title": "title", "started role in": "start_year"}
DEAL_RELATIONS = {"was acquired in year": "year", "was acquired for": "price_usd"}
RELATIONS = [*ORG_RELATIONS, "executive of", *PERSON_RELATIONS, "acquired", *DEAL_RELATIONS]


def triples_to_records(entities: list[dict], relations: list[dict]):
    """Map typed entities and triples to the flat records `assemble` expects.
    When several triples compete for one field, the highest-scoring one wins."""
    orgs: dict[str, dict] = {}
    execs: dict[str, dict] = {}
    acqs: dict[str, dict] = {}
    scores: dict[tuple, float] = {}

    def org(name):
        return orgs.setdefault(name.casefold(), {"name": cell(name, name)})

    def put(rec: dict, key: tuple, field: str, tail: dict, score: float):
        if score >= scores.get((*key, field), -1.0):
            scores[(*key, field)] = score
            rec[field] = cell(tail["text"], tail["text"])

    for e in entities:
        if e.get("label") == "organization":
            org(e["text"])
    for r in sorted(relations, key=lambda r: r.get("score", 0.0)):
        head, tail, rel, score = r["head"], r["tail"], r["relation"], r.get("score", 0.0)
        h = head["text"]
        if rel in ORG_RELATIONS and head.get("type") == "organization":
            put(org(h), ("org", h.casefold()), ORG_RELATIONS[rel], tail, score)
        elif rel == "executive of" and head.get("type") == "person":
            rec = execs.setdefault(h.casefold(), {"person": cell(h, h)})
            put(rec, ("exec", h.casefold()), "organization", tail, score)
        elif rel in PERSON_RELATIONS and head.get("type") == "person":
            rec = execs.setdefault(h.casefold(), {"person": cell(h, h)})
            put(rec, ("exec", h.casefold()), PERSON_RELATIONS[rel], tail, score)
        elif rel == "acquired" and head.get("type") == "organization":
            rec = acqs.setdefault(tail["text"].casefold(), {"target": cell(tail["text"], tail["text"])})
            put(rec, ("acq", tail["text"].casefold()), "acquirer", {"text": h}, score)
        elif rel in DEAL_RELATIONS and head.get("type") == "organization":
            rec = acqs.setdefault(h.casefold(), {"target": cell(h, h)})
            put(rec, ("acq", h.casefold()), DEAL_RELATIONS[rel], tail, score)
    return list(orgs.values()), list(execs.values()), list(acqs.values())


class RelexAdapter(Adapter):
    def __init__(self, cfg: dict):
        super().__init__(cfg)
        from gliner import GLiNER  # heavy import, only when this adapter is used
        self.model = GLiNER.from_pretrained(cfg["model"])
        self.lock = threading.Lock()

    def extract(self, doc: dict, mode: str) -> Result:
        th = self.cfg.get("threshold", 0.5)
        pieces = chunks(doc["text"], self.cfg.get("chunk_words", 250))
        orgs, execs, acqs = [], [], []
        t0 = time.perf_counter()
        for text in pieces:
            with self.lock:
                ents, rels = self.model.inference(
                    [text], labels=ENTITIES, relations=RELATIONS, threshold=th,
                    relation_threshold=self.cfg.get("relation_threshold", th))
            o, e, a = triples_to_records(ents[0], rels[0])
            orgs += o
            execs += e
            acqs += a
        latency = time.perf_counter() - t0
        return Result(output=assemble(merge(orgs, "name"), merge(execs, "person"), merge(acqs, "target")),
                      latency_s=latency, calls=len(pieces))
