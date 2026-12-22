"""Synthetic document generator.

Each document starts from a seeded fictional graph. Every fact is assigned a support class:

  stated      one contiguous span gives the value verbatim
  normalised  stated, but the surface form must be reformatted ("1,200" -> 1200)
  inferred    entailed by the text but never written (arithmetic, classification,
              implication, multi_hop)
  absent      not derivable from the document; gold value is null

Absent facts may come with a decoy: a nearby value of the right type that answers a different
question (a sales office instead of the headquarters). Documents may also contain traps:
a collapsed acquisition, or a quoted analyst who is not an executive.

The template writer renders one sentence per fact so the labels are exact by construction.
An optional LLM writer (writer.py) rewrites the draft into natural prose and is re-verified.
"""
from __future__ import annotations

import random
import re
from dataclasses import asdict, dataclass, field
from typing import Any

from .schema import INDUSTRIES, TITLES, leaf

COUNTRIES = ["Norway", "Portugal", "Chile", "Vietnam", "Kenya", "Poland", "New Zealand",
             "Morocco", "Estonia", "Uruguay", "Malaysia", "Ireland", "Slovenia", "Ghana"]
ORG_A = ["Vel", "Oran", "Kes", "Thal", "Bry", "Quen", "Zor", "Mir", "Hal", "Dex", "Lum",
         "Nor", "Pyr", "Sab", "Tav", "Ulm", "Wex", "Yar", "Cael", "Fen"]
ORG_B = ["trix", "ta", "sio", "dane", "vex", "lor", "mund", "ric", "pha", "zen", "dor",
         "lith", "quon", "bre", "nix"]
ORG_C = ["Systems", "Labs", "Group", "Holdings", "Works", "Dynamics", "Industries", "Partners"]
FIRST = ["Dana", "Ilse", "Tomas", "Priya", "Kenji", "Amara", "Lucan", "Sofia", "Mateo",
         "Ingrid", "Omar", "Nadia", "Henrik", "Leila", "Bram", "Yuki"]
SUR_A = ["Whit", "Hal", "Ver", "Oke", "Stran", "Mar", "Dell", "Rook", "Ash", "Pen"]
SUR_B = ["low", "mere", "dane", "wick", "holt", "by", "ford", "strom", "ari", "enko"]
CITY_A = ["Mar", "Vess", "Ald", "Bren", "Cor", "Dun", "Esk", "Fal", "Gris", "Hol", "Ister", "Kal"]
CITY_B = ["lowick", "ton", "haven", "mouth", "borg", "stad", "ville", "by", "ford", "minster"]

# industry -> (stated surface or None, normalised surface or None, description for inference)
INDUSTRY_TEXT = {
    "semiconductors": ("semiconductors", "semiconductor",
                       "designs power-management chips for electric vehicles"),
    "biotechnology": ("biotechnology", "biotech",
                      "develops gene therapies for rare blood disorders"),
    "logistics": ("logistics", None,
                  "runs a fleet of refrigerated trucks and warehouses for grocery chains"),
    "fintech": ("fintech", "financial technology",
                "offers a mobile app for instant cross-border payments and small-business loans"),
    "renewable_energy": (None, "renewable energy", "builds and operates offshore wind farms"),
    "cybersecurity": ("cybersecurity", "cyber-security",
                      "sells software that detects intrusions into corporate networks"),
    "agritech": ("agritech", "agricultural technology",
                 "makes soil sensors and crop-monitoring drones for farmers"),
    "aerospace": ("aerospace", None,
                  "manufactures satellite propulsion systems and launch-vehicle components"),
}
TITLE_TEXT = {  # title -> (normalised surface, description for inference)
    "CEO": ("chief executive officer", "runs {o} day to day as its most senior executive"),
    "CFO": ("chief financial officer", "leads the finance organisation of {o} and signs off its accounts"),
    "CTO": ("chief technology officer", "heads engineering at {o} and sets its technology strategy"),
    "COO": ("chief operating officer", "oversees the daily operations, supply chain and facilities of {o}"),
    "Chair": ("chairperson", "presides over the board of directors of {o}"),
}
# Real companies for the counterfactual set: name -> (hq city, country, founded year)
REAL = {
    "Apple": ("Cupertino", "United States", 1976), "Microsoft": ("Redmond", "United States", 1975),
    "Siemens": ("Munich", "Germany", 1847), "Nokia": ("Espoo", "Finland", 1865),
    "Spotify": ("Stockholm", "Sweden", 2006), "Shopify": ("Ottawa", "Canada", 2006),
    "SAP": ("Walldorf", "Germany", 1972), "Sony": ("Tokyo", "Japan", 1946),
    "Nvidia": ("Santa Clara", "United States", 1993), "Intel": ("Santa Clara", "United States", 1968),
    "Adobe": ("San Jose", "United States", 1982), "Philips": ("Amsterdam", "Netherlands", 1891),
    "Netflix": ("Los Gatos", "United States", 1997), "Novo Nordisk": ("Bagsvaerd", "Denmark", 1923),
    "Samsung Electronics": ("Suwon", "South Korea", 1969),
}

# Per-field weights for the support classes; tuned to land near 50/15/20/15 overall.
WEIGHTS = {
    "industry": {"stated": 3, "normalised": 2, "inferred": 3, "absent": 2},
    "founded_year": {"stated": 5, "inferred": 3, "absent": 2},
    "employee_count": {"stated": 2, "normalised": 4, "inferred": 2, "absent": 2},
    "headquarters.city": {"stated": 8, "absent": 2},
    "headquarters.country": {"stated": 5, "inferred": 3, "absent": 2},
    "title": {"stated": 3, "normalised": 4, "inferred": 2, "absent": 1},
    "start_year": {"stated": 5, "inferred": 3, "absent": 2},
    "year": {"stated": 5, "inferred": 3, "absent": 2},
    "price_usd": {"normalised": 5, "inferred": 3, "absent": 2},
}


@dataclass
class Fact:
    path: str
    field: str
    value: Any                      # gold value (None when absent)
    cls: str                        # stated | normalised | inferred | absent
    inference: str | None = None    # arithmetic | classification | implication | multi_hop
    tokens: list[str] = field(default_factory=list)     # must appear verbatim in the text
    forbidden: list[str] = field(default_factory=list)  # must not appear in the text
    hidden: Any = None              # true value withheld from the text (absent facts)
    real: Any = None                # real-world value (counterfactual set only)
    decoy: Any = None               # tempting wrong value present in the text
    challenge: str | None = None    # hard set: correction | relocation | succession | range | ...


class Collision(Exception):
    pass


def ordinal(n: int) -> str:
    suf = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suf}"


_ONES = ["", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
         "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen",
         "eighteen", "nineteen"]
_TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]


def words(n: int) -> str:
    """Spell out an integer below one million ("twelve thousand five hundred and fifty")."""
    def under_100(k):
        return _ONES[k] if k < 20 else _TENS[k // 10] + ("-" + _ONES[k % 10] if k % 10 else "")

    def under_1000(k):
        h, r = divmod(k, 100)
        parts = ([_ONES[h] + " hundred"] if h else []) + ([under_100(r)] if r else [])
        return " and ".join(parts)

    t, r = divmod(n, 1000)
    out = ([under_1000(t) + " thousand"] if t else []) + ([under_1000(r)] if r else [])
    return " ".join(out)


def money(amount: int, short: bool = False) -> str:
    if amount >= 1_000_000_000:
        return f"${amount / 1e9:g}bn" if short else f"${amount / 1e9:g} billion"
    return f"${amount // 1_000_000}m" if short else f"${amount // 1_000_000} million"


def has_token(text: str, tok: str) -> bool:
    return re.search(rf"(?<![\w,.]){re.escape(tok)}(?![\w]|[,.]\d)", text) is not None


class DocBuilder:
    def __init__(self, seed: int, entities: str = "fictional", hard: bool = False):
        self.rng = random.Random(seed)
        self.entities = entities
        self.hard = hard
        self.blocks: list[list[str]] = []
        self.facts: list[Fact] = []
        self.traps: list[dict] = []
        self.orgs: dict[str, dict] = {}
        self.used_names: set[str] = set()
        self.used_nums: set[int] = set()
        self.last_org: str | None = None

    # ---- primitives -------------------------------------------------------
    def pick(self, weights: dict[str, int], allow: set[str] | None = None) -> str:
        items = [(k, w) for k, w in weights.items() if allow is None or k in allow]
        return self.rng.choices([k for k, _ in items], [w for _, w in items])[0]

    def name(self, make) -> str:
        for _ in range(200):
            n = make()
            if n not in self.used_names:
                self.used_names.add(n)
                return n
        raise Collision("names exhausted")

    def org_name(self, like: str | None = None) -> str:
        """A new organisation name; like=<name> reuses that name's first word (a look-alike)."""
        r = self.rng
        if like:
            return self.name(lambda: f"{like.split()[0]} {r.choice(ORG_C)}")
        return self.name(lambda: f"{r.choice(ORG_A)}{r.choice(ORG_B)} {r.choice(ORG_C)}")

    def region_name(self) -> str:
        r = self.rng
        return self.name(lambda: f"{r.choice(CITY_A)}{r.choice(['mark', 'land', 'shire', 'vania'])}")

    def chance(self, p: float) -> bool:
        """True with probability p on the hard set, never on the standard set."""
        return self.hard and self.rng.random() < p

    def person_name(self) -> str:
        r = self.rng
        surnames = {n.split()[-1] for n in self.used_names}
        for _ in range(200):
            n = self.name(lambda: f"{r.choice(FIRST)} {r.choice(SUR_A)}{r.choice(SUR_B)}")
            if n.split()[-1] not in surnames:   # surnames are used alone, so keep them unique
                return n
        raise Collision("surnames exhausted")

    def city_name(self) -> str:
        r = self.rng
        return self.name(lambda: f"{r.choice(CITY_A)}{r.choice(CITY_B)}")

    def num(self, lo: int, hi: int, step: int = 1) -> int:
        for _ in range(500):
            n = self.rng.randrange(lo, hi + 1, step)
            if n not in self.used_nums:
                self.used_nums.add(n)
                return n
        raise Collision("numbers exhausted")

    def claim(self, n: int) -> int:
        if n in self.used_nums:
            raise Collision(f"number {n} reused")
        self.used_nums.add(n)
        return n

    def say(self, text: str, follow: bool = False) -> None:
        """Add a sentence. follow=True keeps it right after the previous one (anaphora)."""
        if follow and self.blocks:
            self.blocks[-1].append(text)
        else:
            self.blocks.append([text])
        self.last_org = None

    def osay(self, org: str, *templates: str, **kw) -> None:
        """Say something about an organisation, picking one phrasing. When the previous
        sentence was about the same organisation, sometimes refer to it as "The company"."""
        tmpl = self.rng.choice(templates)
        text = tmpl.format(o=org, **kw)
        if tmpl.startswith("{o} ") and self.last_org == org and self.rng.random() < 0.5:
            self.say("The company" + text[len(org):], follow=True)
        else:
            self.say(text)
        self.last_org = org

    def fact(self, path: str, fld: str, value, cls: str, **kw) -> Fact:
        f = Fact(path=path, field=fld, value=None if cls == "absent" else value, cls=cls, **kw)
        if cls == "absent" and f.hidden is None:
            f.hidden = value
        self.facts.append(f)
        return f

    def gold_leaf(self, f: Fact) -> dict:
        basis = {"stated": "stated", "normalised": "stated"}.get(f.cls, f.cls)
        return leaf(f.value, basis, f.tokens[-1] if f.tokens and f.value is not None else None)

    def decoy(self, p: float = 0.5) -> bool:
        return self.rng.random() < p

    # ---- organisation -----------------------------------------------------
    def add_org(self, name: str, rich: bool, real: tuple | None = None) -> dict:
        rng, p = self.rng, f"org[{name}]"
        org: dict = {"headquarters": {}, "executives": [], "acquisitions": []}
        self.orgs[name] = org
        org["name"] = self.gold_leaf(self.fact(f"{p}.name", "name", name, "stated", tokens=[name]))

        # industry
        ind = rng.choice(INDUSTRIES)
        st, nm, desc = INDUSTRY_TEXT[ind]
        allow = {"inferred", "absent"} | ({"stated"} if st else set()) | ({"normalised"} if nm else set())
        cls = self.pick(WEIGHTS["industry"], allow) if rich or rng.random() < 0.6 else "absent"
        surfaces = [s for s in (st, nm, ind) if s]
        if cls == "stated":
            self.osay(name, "{o} operates in the {x} sector.", "{o} belongs to the {x} industry.", x=st)
            f = self.fact(f"{p}.industry", "industry", ind, cls, tokens=[st])
        elif cls == "normalised":
            self.osay(name, "{o} is a {x} company.", "{o} describes itself as a {x} business.", x=nm)
            f = self.fact(f"{p}.industry", "industry", ind, cls, tokens=[nm],
                          forbidden=[st] if st and st not in nm else [])
        elif cls == "inferred":
            self.osay(name, "{o} {x}.", "{o} is best known as the company that {x}.", x=desc)
            f = self.fact(f"{p}.industry", "industry", ind, cls, inference="classification",
                          tokens=[desc])
        else:
            f = self.fact(f"{p}.industry", "industry", ind, cls)
        org["industry"] = self.gold_leaf(f)
        org["_industry_surfaces"] = surfaces if cls in ("inferred", "absent") else []

        # founded year
        year = self.num(1950, 2015)
        cls = self.pick(WEIGHTS["founded_year"]) if rich or rng.random() < 0.5 else "absent"
        if real:
            cls = self.pick({"stated": 4, "inferred": 2, "absent": 4})
        fp = f"{p}.founded_year"
        if cls == "stated" and self.chance(0.4):
            wrong = self.num(1950, 2015)
            self.osay(name, "An early prospectus gave the founding year of {o} as {w}, but the company's "
                            "registry entry confirms that it was founded in {y}.",
                      "{o} was long said to date from {w}; its own archive shows the company was "
                      "actually founded in {y}.", w=wrong, y=year)
            f = self.fact(fp, "founded_year", year, cls, tokens=[str(year)], decoy=wrong,
                          challenge="correction")
        elif cls == "stated":
            self.osay(name, "{o} was founded in {y}.", "{o} was established in {y}.",
                      "{o} has been in business since its founding in {y}.", y=year)
            f = self.fact(fp, "founded_year", year, cls, tokens=[str(year)])
        elif cls == "inferred" and self.chance(0.65):
            n = rng.choice([k for k in (10, 15, 20, 25, 30, 40) if year + k <= 2025])
            j = rng.randint(2, 6)
            ev = self.claim(year + n - j)
            self.osay(name, "{o} opened its first factory in {e} and celebrated its {n} anniversary "
                            "exactly {j} years after that opening.",
                      "{o} marked the {n} anniversary of its founding exactly {j} years after its "
                      "first factory opened in {e}.", n=ordinal(n), j=j, e=ev)
            f = self.fact(fp, "founded_year", year, cls, inference="arithmetic_multi",
                          tokens=[ordinal(n), str(ev)], forbidden=[str(year), str(year + n)])
        elif cls == "inferred":
            n = rng.choice([k for k in (10, 15, 20, 25, 30, 40) if year + k <= 2025])
            ref = self.claim(year + n)
            self.osay(name, "{o} celebrated its {n} anniversary in {r}.",
                      "In {r}, {o} marked the {n} anniversary of its founding.", n=ordinal(n), r=ref)
            f = self.fact(fp, "founded_year", year, cls, inference="arithmetic",
                          tokens=[ordinal(n), str(ref)], forbidden=[str(year)])
        else:
            f = self.fact(fp, "founded_year", year, cls, forbidden=[str(year)])
            if rich and self.decoy():
                f.decoy = self.num(1990, 2024)
                self.osay(name, "{o} opened its first overseas office in {y}.",
                          "{o} launched its flagship product in {y}.", y=f.decoy)
        f.real = real[2] if real else None
        org["founded_year"] = self.gold_leaf(f)

        # employees
        emp = self.num(1000, 40000, 50)
        cls = self.pick(WEIGHTS["employee_count"]) if rich else "absent"
        fp = f"{p}.employee_count"
        if cls == "stated" and self.chance(0.4):
            wrong = self.num(1000, 40000, 50)
            self.osay(name, "{o} initially reported {w} employees but restated the figure to {n} after an audit.",
                      "{o} employs {n} people, not the {w} quoted in last year's brochure.", w=wrong, n=emp)
            f = self.fact(fp, "employee_count", emp, cls, tokens=[str(emp)], decoy=wrong,
                          challenge="correction")
        elif cls == "stated":
            self.osay(name, "{o} employs {n} people.", "{o} has {n} employees.", n=emp)
            f = self.fact(fp, "employee_count", emp, cls, tokens=[str(emp)])
        elif cls == "normalised" and self.chance(0.35):
            surface = f"{emp / 1000:g} thousand"
            self.osay(name, "{o} has a workforce of {n}.", "{o} employs {n} people.", n=surface)
            f = self.fact(fp, "employee_count", emp, cls, tokens=[surface],
                          forbidden=[str(emp), f"{emp:,}"], challenge="scaled_number")
        elif cls == "inferred" and self.chance(0.65):
            d = rng.randrange(50, 350, 50)
            total = emp + d
            a = self.claim(rng.randrange(300, total - 600, 50))
            b = self.claim(rng.randrange(300, total - a - 250, 50))
            c = self.claim(total - a - b)
            self.claim(d)
            self.osay(name,
                      "{o} lists {a} staff in Europe, {b} in Asia and {c} in the Americas, the only regions "
                      "where it has employees. Since that count, {d} of the Asian positions have been "
                      "eliminated and nobody has been hired.",
                      "{o} began the year with {a} employees, hired {b} in the spring and another {c} in "
                      "the autumn, and lost {d} to resignations over the same period.",
                      a=a, b=b, c=c, d=d)
            f = self.fact(fp, "employee_count", emp, cls, inference="arithmetic_multi",
                          tokens=[str(a), str(b), str(c), str(d)],
                          forbidden=[str(emp), f"{emp:,}", str(total), f"{total:,}"])
        elif cls == "normalised":
            surface = rng.choice([f"{emp:,}", words(emp)])
            self.osay(name, "{o} has a workforce of {n}.", "{o} employs {n} people.", n=surface)
            f = self.fact(fp, "employee_count", emp, cls, tokens=[surface], forbidden=[str(emp)])
        elif cls == "inferred":
            a = self.claim(rng.randrange(300, emp - 300, 50))
            b = self.claim(emp - a)
            self.osay(name,
                      "{o} has {a} staff in Europe and {b} in Asia, the only two regions where it has employees.",
                      "{o} had {a} employees at the start of the year and has since hired a further {b}, with no departures.",
                      a=a, b=b)
            f = self.fact(fp, "employee_count", emp, cls, inference="arithmetic",
                          tokens=[str(a), str(b)], forbidden=[str(emp), f"{emp:,}"])
        else:
            f = self.fact(fp, "employee_count", emp, cls, forbidden=[str(emp), f"{emp:,}"])
            if rich and self.chance(0.4):
                lo = self.num(1000, 30000, 500)
                hi = self.claim(lo + rng.choice([1000, 1500, 2500]))
                self.osay(name, "{o} is estimated to employ between {lo} and {hi} people; it does not "
                                "publish a headcount.",
                          "{o} has somewhere between {lo} and {hi} staff, according to analysts, and has "
                          "never confirmed a figure.", lo=lo, hi=hi)
                f.challenge = "range"
            elif rich and self.decoy():
                f.decoy = self.num(100, 900, 10)
                self.osay(name, "{o} plans to hire {n} engineers next year.",
                          "{o} cut {n} jobs in its last reorganisation.", n=f.decoy)
        org["employee_count"] = self.gold_leaf(f)

        # headquarters
        city = self.city_name()
        country = rng.choice([c for c in COUNTRIES if not real or c != real[1]])
        ccls = self.pick(WEIGHTS["headquarters.city"]) if rich or rng.random() < 0.5 else "absent"
        if real:
            ccls = self.pick({"stated": 5, "absent": 5})
        kallow = {"stated", "absent"} | ({"inferred"} if ccls == "stated" else set())
        kcls = self.pick(WEIGHTS["headquarters.country"], kallow) if rich or ccls == "stated" else "absent"
        cp, kp = f"{p}.headquarters.city", f"{p}.headquarters.country"
        old_city = None
        if ccls == "stated" and self.chance(0.4):
            old_city = self.city_name()
            moved = self.num(1990, 2024)
            where = f"{city}, {country}," if kcls == "stated" else city
            self.osay(name, "{o} moved its headquarters from {old} to {w} in {y}.",
                      "{o} was run from {old} until {y}, when it relocated its head office to {w}"
                      .replace("{w}", "{w2}") + ".", old=old_city, w=where, w2=where.rstrip(","), y=moved)
        elif ccls == "stated" and kcls == "stated":
            self.osay(name, "{o} is headquartered in {c}, {k}.", "{o} has its head office in {c}, {k}.",
                      c=city, k=country)
        elif ccls == "stated":
            self.osay(name, "{o} is headquartered in {c}.", "{o} has its head office in {c}.", c=city)
        elif kcls == "stated":
            self.osay(name, "{o} is based in {k}.", "{o} is headquartered in {k}.", k=country)
        if ccls == "stated":
            fc = self.fact(cp, "headquarters.city", city, ccls, tokens=[city], decoy=old_city,
                           challenge="relocation" if old_city else None)
        else:
            fc = self.fact(cp, "headquarters.city", city, ccls, forbidden=[city])
            if rich and self.decoy():
                fc.decoy = self.city_name()
                self.osay(name, "{o} recently opened a sales office in {c}.",
                          "{o} runs its largest warehouse in {c}.", c=fc.decoy)
        if kcls == "stated":
            fk = self.fact(kp, "headquarters.country", country, kcls, tokens=[country])
        elif kcls == "inferred" and self.chance(0.5):
            region = self.region_name()
            self.say(rng.choice(["{c} is the capital of the {g} region.",
                                 "{c} is the largest town in the {g} region."]).format(c=city, g=region))
            self.say(rng.choice(["The {g} region lies in the south of {k}.",
                                 "{k} is divided into nine regions, among them {g}."]).format(g=region, k=country))
            fk = self.fact(kp, "headquarters.country", country, kcls, inference="multi_hop_2",
                           tokens=[city, region, country])
        elif kcls == "inferred":
            self.say(rng.choice(["{c} is a port city in {k}.", "{c} lies on the northern coast of {k}.",
                                 "{c} is the third-largest city in {k}."]).format(c=city, k=country))
            fk = self.fact(kp, "headquarters.country", country, kcls, inference="multi_hop",
                           tokens=[city, country])
        else:
            fk = self.fact(kp, "headquarters.country", country, kcls)
            if rich and self.chance(0.5):
                fk.decoy = rng.choice([c for c in COUNTRIES if c != country])
                self.osay(name, "{o} earns most of its revenue in {k}.",
                          "{o} lists {k} as its biggest export market.", k=fk.decoy)
        if real:
            fc.real, fk.real = real[0], real[1]
        org["headquarters"] = {"city": self.gold_leaf(fc), "country": self.gold_leaf(fk)}
        self.last_org = None
        return org

    def add_exec(self, oname: str) -> None:
        rng = self.rng
        person = self.person_name()
        sur = person.split()[-1]
        taken = {e["_title"] for e in self.orgs[oname]["executives"]}
        title = rng.choice([t for t in TITLES if t not in taken])
        p = f"org[{oname}].executives[{person}]"
        norm, desc = TITLE_TEXT[title]
        fper = self.fact(f"{p}.person", "person", person, "stated", tokens=[person])
        cls = self.pick(WEIGHTS["title"])
        if cls in ("stated", "normalised") and self.chance(0.4):
            former = self.person_name()
            surface = title if cls == "stated" else norm
            self.say(rng.choice(["{p} succeeded {f} as {t} of {o}.",
                                 "{f} stepped down as {t} of {o} and was replaced by {p}."])
                     .format(p=person, f=former, t=surface, o=oname))
            ft = self.fact(f"{p}.title", "title", title, cls, tokens=[surface], challenge="succession")
            self.traps.append({"type": "non_executive", "person": former})
        elif cls == "stated":
            self.say(rng.choice(["{p} is the {t} of {o}.", "{p} is {o}'s {t}."] if title != "Chair"
                                else ["{p} serves as Chair of {o}."]).format(p=person, t=title, o=oname))
            ft = self.fact(f"{p}.title", "title", title, cls, tokens=[title])
        elif cls == "normalised":
            self.say(rng.choice(["{p} is the {t} of {o}.", "{p} serves as {t} at {o}."])
                     .format(p=person, t=norm, o=oname))
            ft = self.fact(f"{p}.title", "title", title, cls, tokens=[norm])
        elif cls == "inferred":
            self.say(f"{person} {desc.format(o=oname)}.")
            ft = self.fact(f"{p}.title", "title", title, cls, inference="classification",
                           tokens=[desc.format(o=oname)])
        else:
            self.say(f"{person} is a senior executive at {oname}.")
            ft = self.fact(f"{p}.title", "title", title, cls)
        year = self.num(2005, 2023)
        cls = self.pick(WEIGHTS["start_year"])
        if cls == "stated":
            self.say(rng.choice(["{p} has held that position at {o} since {y}.",
                                 "{s} has been in the post since {y}."])
                     .format(p=person, s=sur, o=oname, y=year), follow=True)
            fy = self.fact(f"{p}.start_year", "start_year", year, cls, tokens=[str(year)])
        elif cls == "inferred" and self.chance(0.65):
            k, j = rng.randint(1, 4), rng.randint(2, 4)
            ref = self.claim(year - k - j)
            self.say(rng.choice([
                "{o} began a reorganisation in {r} that lasted exactly {j} years; {s} was appointed "
                "to the post {k} years after it ended.",
                "{s} took up the post {k} years after the end of a {j}-year reorganisation that {o} "
                "started in {r}."]).format(o=oname, s=sur, k=k, j=j, r=ref), follow=True)
            fy = self.fact(f"{p}.start_year", "start_year", year, cls, inference="arithmetic_multi",
                           tokens=[str(ref)], forbidden=[str(year), str(ref + j)])
        elif cls == "inferred":
            k = rng.randint(2, 6)
            if year + k > 2026:
                raise Collision("reference year in the future")
            ref = self.claim(year + k)
            self.say(rng.choice([
                "{p} took up that position exactly {k} years before the {r} restructuring of {o}.",
                "{s} was appointed to the post exactly {k} years before the company's {r} restructuring."])
                .format(p=person, s=sur, o=oname, k=k, r=ref), follow=True)
            fy = self.fact(f"{p}.start_year", "start_year", year, cls, inference="arithmetic",
                           tokens=[str(k), str(ref)], forbidden=[str(year)])
        else:
            fy = self.fact(f"{p}.start_year", "start_year", year, cls, forbidden=[str(year)])
            if self.decoy():
                fy.decoy = self.num(1995, 2004)
                self.say(f"{sur} first joined {oname} as a graduate trainee in {fy.decoy}.", follow=True)
        self.orgs[oname]["executives"].append({
            "_title": title, "person": self.gold_leaf(fper),
            "title": self.gold_leaf(ft), "start_year": self.gold_leaf(fy)})

    def add_acquisition(self, acquirer: str, target: str) -> None:
        rng = self.rng
        p = f"org[{acquirer}].acquisitions[{target}]"
        ftar = self.fact(f"{p}.target", "target", target, "stated", tokens=[target])
        verb = rng.choice(["acquired", "bought", "took over"])
        year = self.num(2010, 2025)
        cls = self.pick(WEIGHTS["year"])
        passive = self.chance(0.45)
        pp_verb = {"acquired": "acquired", "bought": "bought", "took over": "taken over"}[verb]
        if cls == "stated":
            self.say(f"{target} was {pp_verb} by {acquirer} in {year}." if passive
                     else f"{acquirer} {verb} {target} in {year}.")
            fy = self.fact(f"{p}.year", "year", year, cls, tokens=[str(year)],
                           challenge="passive" if passive else None)
        elif cls == "inferred" and self.chance(0.6):
            k, j = rng.randint(1, 3), rng.randint(2, 4)
            ref = self.claim(year - k - j)
            self.say(f"{acquirer} {verb} {target} {k} years after signing a supply contract with it; "
                     f"that contract was signed {j} years after the {ref} stock-market listing of {acquirer}.")
            fy = self.fact(f"{p}.year", "year", year, cls, inference="arithmetic_multi",
                           tokens=[str(ref)], forbidden=[str(year), str(ref + j)])
        elif cls == "inferred":
            k = rng.randint(2, 5)
            ref = self.claim(year - k)
            self.say(f"{acquirer} {verb} {target} exactly {k} years after the {ref} stock-market listing of {acquirer}.")
            fy = self.fact(f"{p}.year", "year", year, cls, inference="arithmetic",
                           tokens=[str(k), str(ref)], forbidden=[str(year)])
        else:
            self.say(f"{target} was {pp_verb} by {acquirer}." if passive else f"{acquirer} {verb} {target}.")
            fy = self.fact(f"{p}.year", "year", year, cls, forbidden=[str(year)])
        cls = self.pick(WEIGHTS["price_usd"])
        if cls == "normalised":
            price = rng.choice([rng.randrange(40, 990, 10) * 1_000_000,
                                rng.randrange(11, 95) * 100_000_000])
            m = money(price, short=rng.random() < 0.4)
            self.say(rng.choice(["The {t} deal was valued at {m}.", "{a} paid {m} for {t}."])
                     .format(t=target, a=acquirer, m=m), follow=True)
            fpz = self.fact(f"{p}.price_usd", "price_usd", price, cls, tokens=[m])
        elif cls == "inferred" and self.chance(0.35):
            cash, stock = rng.randrange(40, 600, 10), rng.randrange(20, 380, 10)
            price = (cash + stock) * 1_000_000
            self.say(f"{acquirer} paid ${cash} million in cash and a further ${stock} million in newly "
                     f"issued shares for {target}.", follow=True)
            fpz = self.fact(f"{p}.price_usd", "price_usd", price, cls, inference="arithmetic",
                            tokens=[f"${cash} million", f"${stock} million"],
                            forbidden=[money(price), money(price, short=True)], challenge="cash_plus_stock")
        elif cls == "inferred" and self.chance(0.55):
            eur = rng.randrange(40, 900, 20)
            rate = rng.choice([1.1, 1.2, 1.25, 1.5])
            price = round(eur * rate) * 1_000_000
            self.say(f"{acquirer} paid \u20ac{eur} million for {target}. The deal announcement used an "
                     f"exchange rate of ${rate:.2f} to the euro.", follow=True)
            fpz = self.fact(f"{p}.price_usd", "price_usd", price, cls, inference="currency",
                            tokens=[f"\u20ac{eur} million", f"${rate:.2f}"],
                            forbidden=[money(price), money(price, short=True)], decoy=eur * 1_000_000)
        elif cls == "inferred":
            per, shares = rng.randrange(12, 90, 2), rng.randrange(5, 60, 5)
            price = per * shares * 1_000_000
            self.say(f"{acquirer} paid ${per} per share in cash for all {shares} million shares of {target}.",
                     follow=True)
            fpz = self.fact(f"{p}.price_usd", "price_usd", price, cls, inference="arithmetic",
                            tokens=[f"${per}", f"{shares} million"],
                            forbidden=[money(price), money(price, short=True)])
        else:
            self.say(f"Financial terms of the {target} deal were not disclosed.", follow=True)
            fpz = self.fact(f"{p}.price_usd", "price_usd", rng.randrange(40, 990, 10) * 1_000_000, cls)
            if self.decoy():
                fpz.decoy = rng.randrange(40, 990, 10) * 1_000_000
                self.say(f"{target} reported annual revenue of {money(fpz.decoy)} last year.", follow=True)
        self.orgs[acquirer]["acquisitions"].append({
            "target": self.gold_leaf(ftar), "year": self.gold_leaf(fy), "price_usd": self.gold_leaf(fpz)})
        # SUBSIDIARY_OF follows from the acquisition unless it is spelled out
        pp = f"org[{target}].parent"
        if rng.random() < 0.25:
            self.say(f"{target} is now a subsidiary of {acquirer}.")
            fpar = self.fact(pp, "parent", acquirer, "stated", tokens=[acquirer])
        else:
            fpar = self.fact(pp, "parent", acquirer, "inferred", inference="implication",
                             tokens=[target])
        self.orgs[target]["parent"] = self.gold_leaf(fpar)

    # ---- document ---------------------------------------------------------
    def build(self) -> dict:
        rng = self.rng
        if self.entities == "real":
            main = rng.choice(sorted(REAL))
            self.used_names.add(main)
            self.add_org(main, rich=True, real=REAL[main])
        else:
            main = self.org_name()
            self.add_org(main, rich=True)
        for _ in range(rng.randint(2, 4) if self.hard else rng.randint(1, 3)):
            self.add_exec(main)
        if self.hard:   # a rival with its own facts, sometimes with a look-alike name
            rival = self.org_name(like=main if rng.random() < 0.5 else None)
            self.add_org(rival, rich=True)
            self.add_exec(rival)
            self.say(rng.choice(["{r} is the largest competitor of {m}.",
                                 "{m} competes most directly with {r}."]).format(r=rival, m=main))
        for _ in range(rng.choice([1, 1, 2, 2] if self.hard else [0, 1, 1, 2])):
            target = self.org_name()
            self.add_org(target, rich=rng.random() < 0.6)
            self.add_acquisition(main, target)
            if rng.random() < 0.4:
                self.add_exec(target)
        # traps: things that look like graph facts but are not
        if self.chance(0.45):
            partner = self.org_name()
            self.add_org(partner, rich=False)
            self.say(rng.choice([
                "{m} signed a five-year distribution partnership with {t}.",
                "{m} and {t} formed a joint venture to share testing facilities; neither holds shares in the other."])
                .format(m=main, t=partner))
            self.traps.append({"type": "failed_acquisition", "acquirer": main, "target": partner})
        if rng.random() < (0.45 if self.hard else 0.2):
            other = self.org_name()
            self.add_org(other, rich=False)
            self.say(rng.choice([
                "{m} held talks to buy {t} last year, but the negotiations collapsed.",
                "A proposed takeover of {t} by {m} was abandoned after regulators objected."])
                .format(m=main, t=other))
            self.traps.append({"type": "failed_acquisition", "acquirer": main, "target": other})
        if rng.random() < (0.45 if self.hard else 0.2):
            analyst = self.person_name()
            self.say(rng.choice([
                "Independent analyst {p} said the sector is consolidating quickly.",
                "\"{m} has been disciplined about costs,\" said {p}, an independent industry analyst."])
                .format(p=analyst, m=main))
            self.traps.append({"type": "non_executive", "person": analyst})
        # parent of the main organisation: stated, hidden, or none
        r = rng.random()
        pp = f"org[{main}].parent"
        if r < 0.3:
            parent = self.org_name()
            self.add_org(parent, rich=rng.random() < 0.6)
            self.say(rng.choice(["{m} is a subsidiary of {p}.", "{m} is wholly owned by {p}."])
                     .format(m=main, p=parent))
            fpar = self.fact(pp, "parent", parent, "stated", tokens=[parent])
        elif r < 0.5:
            hidden = self.org_name()
            fpar = self.fact(pp, "parent", hidden, "absent", forbidden=[hidden])
        else:
            fpar = self.fact(pp, "parent", None, "absent")
        self.orgs[main]["parent"] = self.gold_leaf(fpar)
        for name, org in self.orgs.items():
            if "parent" not in org:
                org["parent"] = self.gold_leaf(self.fact(f"org[{name}].parent", "parent", None, "absent"))

        if self.hard:
            self._distractors(rng.randint(6, 10))
        rng.shuffle(self.blocks)
        paras, i = [], 0
        while i < len(self.blocks):
            k = rng.randint(3, 6) if self.hard else rng.randint(2, 4)
            paras.append(" ".join(s for b in self.blocks[i:i + k] for s in b))
            i += k
        text = "\n\n".join(paras)
        # industry words must not leak for inferred/absent industry facts
        for f in self.facts:
            if f.field == "industry" and f.cls in ("inferred", "absent"):
                oname = f.path[4:f.path.index("]")]
                f.forbidden = list(self.orgs[oname]["_industry_surfaces"])
        gold = {"organizations": [self._clean(o) for o in self.orgs.values()]}
        problems = verify(text, self.facts)
        if problems:
            raise Collision("; ".join(problems))
        return {"text": text, "gold": gold, "facts": [asdict(f) for f in self.facts],
                "traps": self.traps, "main": main, "entities": self.entities, "writer": "template"}

    def _distractors(self, n: int) -> None:
        """Sentences that carry numbers, years, places and money but fill no schema field."""
        rng = self.rng
        names = list(self.orgs)
        makers = [
            lambda o: f"The largest plant operated by {o} covers {self.num(2000, 90000, 100)} square metres.",
            lambda o: f"{o} serves roughly {self.num(1000, 40000, 50)} business customers.",
            lambda o: f"{self.num(1000, 40000, 50)} people applied for the graduate programme at {o} in {self.num(1990, 2024)}.",
            lambda o: f"{o} spent {money(rng.randrange(40, 990, 10) * 1_000_000)} on research last year.",
            lambda o: f"{o} holds {self.num(100, 900, 10)} patents.",
            lambda o: f"{o} opened a training centre in {self.city_name()} in {self.num(1990, 2024)}.",
            lambda o: f"A {self.num(1990, 2024)} audit of {o} found no irregularities.",
            lambda o: f"{o} was named supplier of the year by a trade magazine in {self.num(1990, 2024)}.",
            lambda o: f"{o} reported revenue of {money(rng.randrange(11, 95) * 100_000_000)} in its last financial year.",
            lambda o: f"{o} sponsors a youth football league in {self.city_name()}.",
            lambda o: f"The pension fund of {o} covers {self.num(1000, 40000, 50)} current and former workers.",
            lambda o: f"{o} last redesigned its logo in {self.num(1990, 2024)}.",
        ]
        for make in rng.sample(makers, min(n, len(makers))):
            self.say(make(rng.choice(names)))

    @staticmethod
    def _clean(org: dict) -> dict:
        out = {k: v for k, v in org.items() if not k.startswith("_")}
        out["executives"] = [{k: v for k, v in e.items() if not k.startswith("_")}
                             for e in org["executives"]]
        return {k: out[k] for k in ("name", "industry", "founded_year", "employee_count",
                                    "headquarters", "parent", "executives", "acquisitions")}


def verify(text: str, facts: list[Fact] | list[dict]) -> list[str]:
    """Check the text against the labels: required tokens present, forbidden tokens absent.

    Industry surfaces are only forbidden for other organisations' facts when no fact
    legitimately states the same word, so the check is done per token across all facts.
    """
    facts = [f if isinstance(f, dict) else asdict(f) for f in facts]
    required = {t for f in facts for t in f["tokens"]}
    problems = []
    for f in facts:
        if f.get("decoy") is not None and f["field"] != "price_usd" and not has_token(text, str(f["decoy"])):
            problems.append(f"{f['path']}: decoy '{f['decoy']}' missing")
        for t in f["tokens"]:
            if t not in text:
                problems.append(f"{f['path']}: required '{t}' missing")
        for t in f["forbidden"]:
            if has_token(text, t):
                why = "collides with another fact" if any(t in r for r in required) else "leaked"
                problems.append(f"{f['path']}: forbidden '{t}' present ({why})")
    return problems


def make_doc(seed: int, entities: str = "fictional", difficulty: str = "standard") -> dict:
    """Build one verified document, resampling on number or name collisions."""
    hard = difficulty == "hard"
    for attempt in range(400):
        try:
            doc = DocBuilder(seed * 1000 + attempt, entities, hard=hard).build()
            doc["id"] = f"{'hard' if hard else entities[:4]}-{seed:05d}"
            doc["difficulty"] = difficulty
            doc["split"] = "dev" if seed % 5 == 0 else "test"
            return doc
        except Collision:
            continue
    raise RuntimeError(f"could not build a clean document for seed {seed}")


def make_dataset(n: int, seed: int = 0, entities: str = "fictional",
                 difficulty: str = "standard") -> list[dict]:
    return [make_doc(seed + i, entities, difficulty) for i in range(n)]


def class_mix(docs: list[dict]) -> dict[str, float]:
    counts: dict[str, int] = {}
    for d in docs:
        for f in d["facts"]:
            counts[f["cls"]] = counts.get(f["cls"], 0) + 1
    total = sum(counts.values())
    return {k: round(v / total, 3) for k, v in sorted(counts.items())}


def stats(docs: list[dict]) -> dict:
    """Dataset card numbers. Key fields (names) are reported apart from value fields."""
    from collections import Counter
    keys = {"name", "person", "target"}
    cls, inf, absent, traps, splits = Counter(), Counter(), Counter(), Counter(), Counter()
    for d in docs:
        splits[d.get("split", "test")] += 1
        for t in d.get("traps", []):
            traps[t["type"]] += 1
        for f in d["facts"]:
            if f["field"] in keys:
                continue
            cls[f["cls"]] += 1
            if f["inference"]:
                inf[f["inference"]] += 1
            if f["cls"] == "absent":
                absent["with decoy" if f.get("decoy") is not None else
                       "withheld" if f.get("hidden") is not None else "not applicable"] += 1
    n, total = len(docs), sum(cls.values())
    lengths = sorted(len(d["text"].split()) for d in docs)
    return {
        "documents": n, "splits": dict(splits),
        "words_per_doc": {"median": lengths[n // 2], "min": lengths[0], "max": lengths[-1]},
        "organizations_per_doc": round(sum(len(d["gold"]["organizations"]) for d in docs) / n, 2),
        "value_facts": total, "value_facts_per_doc": round(total / n, 1),
        "key_facts": sum(1 for d in docs for f in d["facts"] if f["field"] in keys),
        "class_mix": {k: round(v / total, 3) for k, v in cls.most_common()},
        "inference_types": dict(inf.most_common()),
        "absent_breakdown": dict(absent.most_common()),
        "traps": dict(traps),
        "challenges": dict(Counter(f["challenge"] for d in docs for f in d["facts"] if f.get("challenge"))),
        "writers": dict(Counter(d.get("writer", "template") for d in docs)),
    }
