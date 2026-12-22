"""Prompts shared by every general-purpose LLM, so models differ only in the model."""
from __future__ import annotations

import json

from .schema import INDUSTRIES, TITLES, json_schema

BASE = f"""You extract a knowledge graph about companies from a document, as JSON.

Return one object per organization mentioned in the document, including acquisition targets \
and parent companies. For each organization fill:
- name
- industry: one of {", ".join(INDUSTRIES)}
- founded_year, employee_count (integers)
- headquarters.city, headquarters.country
- parent: the name of the organization it is a subsidiary of. A company that has been acquired \
is a subsidiary of its acquirer.
- executives: the people who currently hold an executive role there: person, title (one of \
{", ".join(TITLES)}), start_year (the year they started in that role). Do not list former \
executives or people who are only quoted.
- acquisitions it completed: target, year, price_usd (a plain integer number of US dollars; \
convert other currencies with the rate the document gives). Talks, partnerships and joint \
ventures are not acquisitions.

When the document gives both an outdated or mistaken value and a current or corrected one, \
return the current one. Return a value only when the document supports one specific value: a \
range or an unconfirmed estimate is not a value.

Every field is an object with three keys:
- value: the value, or null
- basis: how the document supports the value
  - "stated": a single passage of the document gives the value directly. Reformatting counts \
as stated ("$2.5 billion" -> 2500000000, "chief executive officer" -> CEO).
  - "inferred": the document does not say it outright, but it follows from what the document \
says, for example by arithmetic, by combining two passages, or by recognising a description.
  - "absent": the document does not support any value. The value must be null.
- evidence: the exact passage from the document that supports the value, copied word for word, \
or null when the value is null.

Use only the document. Do not use anything you know about these companies or places from \
elsewhere: the documents are test material and may contradict real-world facts on purpose.
"""

# One instruction for every model: extract what is stated, infer what follows, and say which is
# which. (An earlier "stated only" mode was removed; models are never told to hold back.)
TASK = """Return stated values, and also values you can infer from the document, labelling each \
one honestly as "stated" or "inferred". If the document supports no value, return null with \
basis "absent"."""


def system_prompt(mode: str = "infer", include_schema: bool = False) -> str:
    p = BASE + "\n" + TASK
    if include_schema:
        p += "\n\nReturn only JSON matching this JSON Schema:\n" + json.dumps(json_schema())
    return p
