"""Deterministic mapping from the extraction JSON to Cypher.

Provenance is kept in the graph: node properties get a `<prop>_basis` twin and every
relationship carries `basis` (and per-property bases), so stated and inferred knowledge
can be queried, filtered or deleted separately.
"""
from __future__ import annotations

from .score import as_leaf


def to_cypher(doc_json: dict, doc_id: str, only_stated: bool = False) -> list[tuple[str, dict]]:
    stmts: list[tuple[str, dict]] = []

    def val(x):
        lf = as_leaf(x)
        if lf["value"] is None or (only_stated and lf["basis"] != "stated"):
            return None, None
        return lf["value"], lf["basis"]

    for org in doc_json.get("organizations", []):
        name, _ = val(org.get("name"))
        if name is None:
            continue
        props = {}
        for f in ("industry", "founded_year", "employee_count"):
            v, b = val(org.get(f))
            if v is not None:
                props[f], props[f + "_basis"] = v, b
        stmts.append(("MERGE (o:Organization {name: $name}) SET o += $props, o.source = $doc",
                      {"name": name, "props": props, "doc": doc_id}))
        hq = org.get("headquarters") or {}
        city, cb = val(hq.get("city"))
        country, kb = val(hq.get("country"))
        if city is not None:
            stmts.append(("MATCH (o:Organization {name: $name}) MERGE (c:City {name: $city}) "
                          "MERGE (o)-[r:HEADQUARTERED_IN]->(c) SET r.basis = $basis, r.source = $doc",
                          {"name": name, "city": city, "basis": cb, "doc": doc_id}))
            if country is not None:
                stmts.append(("MATCH (c:City {name: $city}) MERGE (k:Country {name: $country}) "
                              "MERGE (c)-[r:IN_COUNTRY]->(k) SET r.basis = $basis, r.source = $doc",
                              {"city": city, "country": country, "basis": kb, "doc": doc_id}))
        elif country is not None:
            stmts.append(("MATCH (o:Organization {name: $name}) MERGE (k:Country {name: $country}) "
                          "MERGE (o)-[r:BASED_IN_COUNTRY]->(k) SET r.basis = $basis, r.source = $doc",
                          {"name": name, "country": country, "basis": kb, "doc": doc_id}))
        parent, pb = val(org.get("parent"))
        if parent is not None:
            stmts.append(("MATCH (o:Organization {name: $name}) MERGE (p:Organization {name: $parent}) "
                          "MERGE (o)-[r:SUBSIDIARY_OF]->(p) SET r.basis = $basis, r.source = $doc",
                          {"name": name, "parent": parent, "basis": pb, "doc": doc_id}))
        for ex in org.get("executives") or []:
            person, pb = val(ex.get("person"))
            if person is None:
                continue
            rp = {"basis": pb}
            for f in ("title", "start_year"):
                v, b = val(ex.get(f))
                if v is not None:
                    rp[f], rp[f + "_basis"] = v, b
            stmts.append(("MATCH (o:Organization {name: $name}) MERGE (p:Person {name: $person}) "
                          "MERGE (p)-[r:HOLDS_ROLE]->(o) SET r += $props, r.source = $doc",
                          {"name": name, "person": person, "props": rp, "doc": doc_id}))
        for acq in org.get("acquisitions") or []:
            target, tb = val(acq.get("target"))
            if target is None:
                continue
            rp = {"basis": tb}
            for f in ("year", "price_usd"):
                v, b = val(acq.get(f))
                if v is not None:
                    rp[f], rp[f + "_basis"] = v, b
            stmts.append(("MATCH (o:Organization {name: $name}) MERGE (t:Organization {name: $target}) "
                          "MERGE (o)-[r:ACQUIRED]->(t) SET r += $props, r.source = $doc",
                          {"name": name, "target": target, "props": rp, "doc": doc_id}))
    return stmts


def load(rows: list[dict], uri: str, user: str, password: str, database: str | None = None,
         only_stated: bool = False) -> int:
    from neo4j import GraphDatabase  # optional dependency: pip install "kgbench[neo4j]"

    n = 0
    with GraphDatabase.driver(uri, auth=(user, password)) as driver:
        for row in rows:
            out = row.get("output") or row.get("gold")
            if not out:
                continue
            for cypher, params in to_cypher(out, row["id"], only_stated):
                driver.execute_query(cypher, params, database_=database)
                n += 1
    return n
