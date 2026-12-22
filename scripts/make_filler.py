"""Write a corpus of neutral background paragraphs used to lengthen documents.

    .venv/bin/python scripts/make_filler.py [--out data/filler.jsonl] [--rounds 2]

The paragraphs are trade-press style prose with no names, no numbers and none of the words the
benchmark's fields can take, so adding them to a document cannot add, remove or change a fact.
Each paragraph is checked by `clean()` and dropped if it breaks a rule.
"""
from __future__ import annotations

import argparse
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import anthropic

from kgbench.cli import load_dotenv
from kgbench.generate import COUNTRIES, INDUSTRY_TEXT, TITLE_TEXT

TOPICS = """how chip fabrication plants schedule maintenance shutdowns
clean-room discipline and contamination control in wafer production
the long lead times for specialised manufacturing equipment
how drug candidates move from laboratory research to clinical trials
cold-chain handling of temperature-sensitive medicines
regulatory review of new therapies and why it takes so long
how refrigerated trucking fleets plan their routes
warehouse layout, picking and the economics of pallet storage
port congestion and how shippers respond to delays
how card payments are authorised, cleared and settled
small-business lending and how lenders judge credit risk
fraud monitoring in mobile payment services
how offshore wind turbines are installed and maintained
grid connection queues and the problem of intermittent generation
the economics of long-term power purchase agreements
how intrusion detection works on a corporate network
incident response practice after a data breach
phishing, staff training and the human side of security
soil moisture sensing and precision irrigation on farms
how drones are used to survey crops
seed selection, crop rotation and soil health
how satellite propulsion systems are tested before launch
supply chains for launch-vehicle components
orbital debris and end-of-life planning for satellites
how boards of directors divide work among committees
the annual audit cycle and what auditors actually check
how companies set and review executive pay
succession planning in large organisations
how graduate recruitment programmes are run
remote work, office leases and the future of headquarters buildings
how companies choose where to open regional offices
integrating two businesses after a merger
how competition regulators review proposed takeovers
due diligence before buying a business
how stock-market listings are prepared
investor relations and quarterly reporting routines
how procurement teams negotiate supplier contracts
quality certification and factory inspections
patent filing strategy and the cost of protecting inventions
research budgets and how firms decide what to fund
customer support operations and service-level targets
how trade magazines compile supplier rankings
industrial energy costs and efficiency programmes
workplace safety programmes in heavy industry
pension funds and how companies manage retirement obligations
corporate rebranding and logo redesign projects
sponsorship of local sport and community programmes
how distribution partnerships are structured
joint ventures and why they often disappoint
currency risk and how exporters hedge it
how freight insurance works
the role of industry analysts and how they form their views
labour shortages in skilled trades
apprenticeships and vocational training
how training centres for technical staff are run
environmental reporting and emissions accounting
water use and waste treatment at industrial sites
how product recalls are managed
inventory management and the cost of holding stock
how firms forecast demand""".split("\n")

BANNED = sorted({w for st, nm, _ in INDUSTRY_TEXT.values() for w in (st, nm) if w}
                | {"biotechnology", "financial technology", "agricultural technology", "renewable energy"}
                | {n for n, _ in TITLE_TEXT.values()} | {"chief executive", "chairman", "chairwoman"})
BANNED_RE = re.compile("|".join(re.escape(w) for w in BANNED), re.I)
PROPER_RE = re.compile(r"(?<![.!?]\s)(?<!^)(?<![\"(])\b[A-Z][a-z]")   # a capital that does not start a sentence
ACRONYM_RE = re.compile(r"\b[A-Z]{2,}\b")

PROMPT = """Write {n} paragraphs of neutral trade-press background prose about: {topic}.

Each paragraph is 90 to 140 words and stands on its own. Vary how the paragraphs open.

Strict rules, because the text is used as filler in a test where it must not carry any facts:
- No proper nouns at all: no names of companies, people, places, countries, nationalities, \
languages, products, laws, agencies, months or days.
- No digits and no specific quantities, dates, years, percentages or amounts of money. Use vague \
wording such as "several", "a few years", "a large share".
- No acronyms and no words in capitals. The only capital letter in a sentence is its first letter.
- No first person, no questions, no quotations, no lists, no headings, no dashes.
- Do not use any of these words or phrases: {banned}, {roles}.
- Write about practices in general, never about a particular organisation.

Separate paragraphs with one blank line and output nothing else."""


def clean(par: str) -> bool:
    words = len(par.split())
    return (60 <= words <= 190 and not re.search(r"\d", par) and not BANNED_RE.search(par)
            and not ACRONYM_RE.search(par) and not PROPER_RE.search(par)
            and not any(c.casefold() in par.casefold() for c in COUNTRIES)
            and not re.search(r"\b(CEO|CFO|CTO|COO|Chair)\b", par) and "\n" not in par.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/filler.jsonl")
    ap.add_argument("--model", default="claude-opus-5-5")
    ap.add_argument("--rounds", type=int, default=2)
    ap.add_argument("--paragraphs", type=int, default=12)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    load_dotenv()
    client = anthropic.Anthropic()

    def one(job):
        topic, rnd = job
        extra = "" if rnd == 0 else "\n\nTake a different angle from the obvious one: focus on costs, risks and common mistakes."
        try:
            with client.messages.stream(
                model=a.model, max_tokens=8000,
                messages=[{"role": "user", "content": PROMPT.format(
                    n=a.paragraphs, topic=topic, banned=", ".join(BANNED),
                    roles="chief executive, chief financial officer, chairperson") + extra}],
            ) as stream:
                msg = stream.get_final_message()
            text = "".join(b.text for b in msg.content if b.type == "text")
        except anthropic.APIError as e:
            print("failed:", topic, type(e).__name__)
            return topic, [], 0
        pars = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
        return topic, [p for p in pars if clean(p)], len(pars)

    jobs = [(t, r) for r in range(a.rounds) for t in TOPICS]
    kept, seen, total = [], set(), 0
    with ThreadPoolExecutor(a.workers) as pool:
        for topic, pars, n in pool.map(one, jobs):
            total += n
            for p in pars:
                if p not in seen:
                    seen.add(p)
                    kept.append({"topic": topic, "text": p})
    Path(a.out).write_text("".join(json.dumps(k) + "\n" for k in kept))
    words = sum(len(k["text"].split()) for k in kept)
    print(f"{len(kept)} of {total} paragraphs kept, {words} words -> {a.out}")


if __name__ == "__main__":
    main()
