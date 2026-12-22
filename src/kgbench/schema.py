"""The target graph schema, expressed as the JSON document every model must return.

Graph mapping (see loader.py):
  (:Organization {name, industry, founded_year, employee_count})
  (:Organization)-[:HEADQUARTERED_IN]->(:City {name})-[:IN_COUNTRY]->(:Country {name})
  (:Organization)-[:SUBSIDIARY_OF]->(:Organization)
  (:Person {name})-[:HOLDS_ROLE {title, start_year}]->(:Organization)
  (:Organization)-[:ACQUIRED {year, price_usd}]->(:Organization)

Every leaf is {"value", "basis", "evidence"} so provenance travels with the value.
"""
from __future__ import annotations

INDUSTRIES = [
    "semiconductors", "biotechnology", "logistics", "fintech",
    "renewable_energy", "cybersecurity", "agritech", "aerospace",
]
TITLES = ["CEO", "CFO", "CTO", "COO", "Chair"]
BASIS = ["stated", "inferred", "absent"]

# field name -> type; "enum:<name>" refers to ENUMS
ENUMS = {"industry": INDUSTRIES, "title": TITLES}
ORG_FIELDS = {
    "name": "string",
    "industry": "enum:industry",
    "founded_year": "integer",
    "employee_count": "integer",
    "headquarters.city": "string",
    "headquarters.country": "string",
    "parent": "string",
}
EXEC_FIELDS = {"person": "string", "title": "enum:title", "start_year": "integer"}
ACQ_FIELDS = {"target": "string", "year": "integer", "price_usd": "integer"}
# list name -> (key field, fields)
LISTS = {"executives": ("person", EXEC_FIELDS), "acquisitions": ("target", ACQ_FIELDS)}
YEAR_FIELDS = {"founded_year", "start_year", "year"}


def field_type(path_field: str) -> str:
    """Type of a leaf given its field name (last path component group)."""
    for fields in (ORG_FIELDS, EXEC_FIELDS, ACQ_FIELDS):
        if path_field in fields:
            return fields[path_field]
    raise KeyError(path_field)


DESCRIPTIONS = {
    "name": "The organization's name.",
    "industry": "The industry the organization operates in.",
    "founded_year": "The year the organization was founded.",
    "employee_count": "The total number of people the organization employs.",
    "headquarters.city": "The city where the organization has its headquarters.",
    "headquarters.country": "The country where the organization has its headquarters.",
    "parent": "The name of the company this organization is a subsidiary of.",
    "person": "The executive's full name.",
    "title": "The executive's job title.",
    "start_year": "The year the executive started in this job title.",
    "target": "The organization that was acquired.",
    "year": "The year the acquisition happened.",
    "price_usd": "The acquisition price in US dollars, as a plain integer.",
    "basis": ("'stated' if a single passage gives the value directly, 'inferred' if it only "
              "follows from the document, 'absent' (with a null value) if unsupported."),
    "evidence": "The exact passage of the document supporting the value, or null.",
}


def _leaf(ftype: str, describe: str | None = None) -> dict:
    if ftype.startswith("enum:"):
        value = {"type": ["string", "null"], "enum": [*ENUMS[ftype[5:]], None]}
    else:
        value = {"type": [ftype, "null"]}
    basis: dict = {"type": "string", "enum": BASIS}
    evidence: dict = {"type": ["string", "null"]}
    if describe:
        value["description"] = DESCRIPTIONS[describe]
        basis["description"] = DESCRIPTIONS["basis"]
        evidence["description"] = DESCRIPTIONS["evidence"]
    return {
        "type": "object",
        "properties": {
            "value": value,
            "basis": basis,
            "evidence": evidence,
        },
        "required": ["value", "basis", "evidence"],
        "additionalProperties": False,
    }


def _obj(props: dict) -> dict:
    return {"type": "object", "properties": props, "required": list(props),
            "additionalProperties": False}


def json_schema(describe: bool = False) -> dict:
    """Strict JSON Schema (all keys required, no extras) accepted by structured-output APIs.

    describe=True adds a description to every field, for extraction models that take no
    instructions and read their rules from the schema.
    """
    d = (lambda f: f) if describe else (lambda f: None)
    org: dict = {}
    hq: dict = {}
    for f, t in ORG_FIELDS.items():
        if f.startswith("headquarters."):
            hq[f.split(".", 1)[1]] = _leaf(t, d(f))
        else:
            org[f] = _leaf(t, d(f))
    org["headquarters"] = _obj(hq)
    for lname, (_, fields) in LISTS.items():
        org[lname] = {"type": "array", "items": _obj({f: _leaf(t, d(f)) for f, t in fields.items()})}
    return _obj({"organizations": {"type": "array", "items": _obj(org)}})


def leaf(value, basis: str | None = None, evidence: str | None = None) -> dict:
    if basis is None:
        basis = "absent" if value is None else "stated"
    return {"value": value, "basis": basis, "evidence": evidence}
