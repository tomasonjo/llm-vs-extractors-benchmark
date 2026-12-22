"""Lengthen documents without changing their facts.

A long document is a base document whose paragraphs are spread, in their original order, through
neutral background paragraphs (data/filler.jsonl, see scripts/make_filler.py) plus extra
distractor sentences about the document's own organisations. Gold labels, facts and traps are
copied unchanged, so the same graph is tested at every length and any change in score is due to
length alone. Every result is re-verified against the labels.

Sizes are in approximate tokens (characters / 4); real token counts depend on the tokenizer.
"""
from __future__ import annotations

import json
import random
import re

from .generate import money, verify

CHARS_PER_TOKEN = 4.0


def approx_tokens(text: str) -> int:
    return round(len(text) / CHARS_PER_TOKEN)


def _distractors(doc: dict, rng: random.Random, n: int) -> list[str]:
    """Numeric sentences about the document's organisations that fill no schema field.
    Numbers already in the text, or forbidden by a label, are never reused."""
    taken = set(re.findall(r"\d[\d,]*", doc["text"]))
    taken |= {t for f in doc["facts"] for t in f["forbidden"]}
    orgs = [o["name"]["value"] for o in doc["gold"]["organizations"]]

    def fresh(lo, hi, step=1):
        for _ in range(200):
            v = str(rng.randrange(lo, hi + 1, step))
            if v not in taken:
                taken.add(v)
                return v
        return None

    makers = [
        lambda o: (v := fresh(1000, 40000, 50)) and f"{o} processed {v} warranty claims over the period.",
        lambda o: (v := fresh(1000, 40000, 50)) and f"The staff canteen at {o} serves about {v} meals a week.",
        lambda o: (v := fresh(2000, 90000, 100)) and f"{o} leases {v} square metres of storage space.",
        lambda o: (v := fresh(100, 900, 10)) and f"{o} ran {v} supplier audits last year.",
        lambda o: (v := fresh(1000, 40000, 50)) and f"Some {v} visitors toured the main site of {o} during its open days.",
        lambda o: (v := fresh(100, 900, 10)) and f"{o} lists {v} approved suppliers.",
        lambda o: f"{o} budgeted {money(rng.randrange(40, 990, 10) * 1_000_000)} for equipment upgrades.",
        lambda o: (v := fresh(1000, 40000, 50)) and f"{o} shipped {v} replacement units under its service plan.",
        lambda o: (v := fresh(1990, 2024)) and f"{o} renewed its quality certification in {v}.",
        lambda o: (v := fresh(1990, 2024)) and f"The employee handbook at {o} was last revised in {v}.",
    ]
    out = []
    for _ in range(n * 3):
        s = rng.choice(makers)(rng.choice(orgs))
        if s and len(out) < n:
            out.append(s)
    return out


def lengthen(doc: dict, tokens: int, filler: list[str], seed: int = 0, attempts: int = 20,
             strict: bool = True, units: list[str] | None = None) -> dict:
    """Return a copy of `doc` padded to about `tokens` tokens."""
    # units: the pieces that must stay whole (default: each paragraph; for articles, each article)
    base = units or doc["text"].split("\n\n")
    need = tokens * CHARS_PER_TOKEN - len(doc["text"])
    for attempt in range(attempts):
        rng = random.Random(f"{doc['id']}:{tokens}:{seed}:{attempt}")
        extra = _distractors(doc, rng, max(4, tokens // 1200))
        pool = filler[:]
        rng.shuffle(pool)
        pads, size = [], 0
        while pool and size < need:
            par = pool.pop()
            if extra and rng.random() < 0.5:      # tuck a distractor sentence into the paragraph
                sents = re.split(r"(?<=[.!?]) ", par)
                sents.insert(rng.randrange(len(sents) + 1), extra.pop())
                par = " ".join(sents)
            pads.append(par)
            size += len(par) + 2
        if size < need:
            raise ValueError(f"filler corpus too small for {tokens} tokens")
        # keep the base paragraphs in order and drop them at random positions among the padding
        slots = sorted(rng.sample(range(len(pads) + 1), k=min(len(base), len(pads) + 1)))
        slots += [len(pads)] * (len(base) - len(slots))
        out, b = [], 0
        for i in range(len(pads) + 1):
            while b < len(base) and slots[b] == i:
                out.append(base[b])
                b += 1
            if i < len(pads):
                out.append(pads[i])
        text = "\n\n".join(out)
        # strict=False (combined documents): a value inferred for one organisation may be stated
        # for an unrelated one, so only check that nothing required was lost.
        problems = [x for x in verify(text, doc["facts"]) if strict or "forbidden" not in x]
        if not problems:
            new = {**doc, "text": text, "id": f"{doc['id']}-{tokens}", "base_id": doc["id"],
                   "target_tokens": tokens, "approx_tokens": approx_tokens(text)}
            # where in the document each base paragraph ended up (0 = start, 1 = end)
            new["positions"] = [round(text.index(p) / len(text), 3) for p in base]
            return new
    raise RuntimeError(f"could not lengthen {doc['id']} to {tokens} tokens cleanly")


# ---------------------------------------------------------------------------------------------
# Documents where the amount of information grows with length
# ---------------------------------------------------------------------------------------------

# Fresh name parts. Base documents draw names from small pools, so two of them often share a
# surname or a city; before merging, every organisation stem, surname, city and region is swapped
# for a name that is unique within the merged document.
_N_ORG = (["Bex", "Cal", "Dro", "Eld", "Fyn", "Gar", "Hux", "Ivo", "Jor", "Kel", "Lyn", "Mox", "Nev", "Ost",
           "Pax", "Rin", "Sol", "Tur", "Ulv", "Wex", "Xan", "Yor", "Zel", "Arv", "Bri", "Cyd"],
          ["ana", "eco", "ido", "ura", "ent", "ium", "ova", "yte", "ark", "ell", "ion", "ux", "ave", "ore",
           "ith", "onn", "esk", "ula", "amo", "ix"])
_N_SUR = (["Bar", "Cle", "Dov", "Eng", "Fro", "Gil", "Hen", "Ing", "Jas", "Kor", "Lin", "Mos", "Nor", "Orm",
           "Pry", "Ras", "Sten", "Tav", "Und", "Vik", "Wen", "Yel", "Zim", "Abb", "Bly", "Cro"],
          ["berg", "sen", "ley", "man", "ovic", "ham", "croft", "well", "gard", "ström", "ev", "ner", "kov",
           "dal", "worth", "lund", "ini", "aro", "quist", "more"])
_N_CITY = (["Ar", "Bel", "Cas", "Dor", "Elm", "Fen", "Glen", "Har", "Ing", "Jar", "Kirk", "Lang", "Mel", "Nor",
            "Oak", "Pem", "Rav", "Sand", "Thorn", "Ul", "Wal", "Yar", "Ash", "Birk", "Cran", "Dal"],
           ["bury", "field", "gate", "hurst", "wick", "dale", "port", "stead", "bridge", "holm", "ness",
            "worth", "combe", "leigh", "wood", "fell", "burn", "cliff", "thorpe", "well"])
_REGION_END = ["mark", "land", "shire", "vania"]

# Realistic names for the real-world style. Company stems and surnames are ordinary ones; towns stay
# invented so that no model can answer a headquarters question from memory.
REAL_ORG = """Meridian Northgate Calloway Harrow Kestrel Ashford Bellwether Cobalt Dunmore Everline Fairmont
Granite Halcyon Ironbridge Juniper Kingsley Lakeshore Marlowe Newbury Orchard Pinnacle Quarry Redwood
Sterling Tidewater Upland Vanguard Westbrook Yarrow Zenith Alder Beacon Cedar Driftwood Ember Foxglove
Gable Harbor Islington Jasper Keystone Linden Maple Nettle Oakhurst Pemberton Quill Rookwood Saffron
Thistle Umber Verity Wren Arden Blackwell Castell Delmar Eastwick Fenwick Glenrock Hollis Ingram Jarrow
Kelso Lowell Marchetti Norwood Oberon Prescott Quimby Ridgeway Sandoval Trevino Ulrich Valmont Whitlock
Yardley Zamora Atwater Brannock Caldera Dovetail Elmhurst Fairchild Greaves Hartwell Inverness Jessup
Kirkland Larkin Montrose Nightingale Okafor Pallister Quintana Rosedale Summit Tamarack Underhill Vesper
Winslow Yates Abernathy Bancroft Corvane Dalton Eskridge Fielding Garrick Hawthorne Ironwood Kensington
Lockridge Mercer Northam Overton Paragon Ramsey Selwyn Trident Varley Wexford""".split()
REAL_SUR = """Andersson Okonkwo Nakamura Fernandez Kowalski Haddad Lindqvist Moreau Nguyen Petrov Castillo
Dubois Eriksen Fofanah Gupta Hoffmann Ivanova Jansen Kimura Laurent Mbeki Novak Oyelaran Papadakis
Ramirez Schneider Takahashi Ueda Vasquez Wojcik Yilmaz Zhang Abdi Bianchi Chowdhury Delgado Esposito
Farouk Gonzaga Horvath Ismail Jovanovic Kaplan Lombardi Mahlangu Nielsen Olawale Popescu Quiroga
Rossi Sorensen Tanaka Uzun Varga Watanabe Xavier Yamamoto Zielinski Achebe Bergstrom Costa Demir
Ekström Fontaine Georgiou Hashemi Iyer Jaramillo Kruger Lehtonen Mendoza Nasser Ortega Pillay Rahman
Salazar Thapa Urquhart Vermeulen Wanjiru Yoon Zubiri Alvarez Bakker Cardoso Dlamini Engel Ferrari
Grigoryan Hernandez Ibarra Johansson Khumalo Lindgren Mukherjee Navarro Osei Pereira Reinholt Sato
Tkachenko Umarov Valdez Weiss Yusuf Zapata Amoah Bajwa Coelho Drozd Eze Friedrich Galvez Hussain
Ilves Juarez Kovacs Lang Marchand Ndlovu Olsen Pavlov Rasool Sandberg Toivonen Vidal Wagner Yadav
Aguilar Banerjee Cho Diaz Egorov Forde Guerrero Hakimi Ito Jung Karlsson Leclerc Mwangi Nowak Obi
Park Ruiz Silva Tran Usman Vogel Wu Yeo Zaman""".split()


def _vocab() -> dict[str, str]:
    """Every name part the generator can produce -> its class."""
    from .generate import CITY_A, CITY_B, ORG_A, ORG_B, SUR_A, SUR_B
    v = {a + b: "sur" for a in SUR_A for b in SUR_B}
    v |= {a + b: "city" for a in CITY_A for b in CITY_B}
    v |= {a + e: "region" for a in CITY_A for e in _REGION_END}
    v |= {a + b: "org" for a in ORG_A for b in ORG_B}
    return v


def _rename(doc: dict, rng: random.Random, used: set[str], style: str = "invented") -> dict:
    """Swap every generated name in the document (text and labels alike) for a fresh one."""
    vocab = _vocab()
    raw = json.dumps(doc, ensure_ascii=False)
    found = sorted(set(re.findall(r"\b(" + "|".join(sorted(vocab, key=len, reverse=True)) + r")\b", raw)))
    mapping = {}
    for old in found:
        a, b = {"org": _N_ORG, "sur": _N_SUR, "city": _N_CITY, "region": (_N_CITY[0], _REGION_END)}[vocab[old]]
        if style == "real" and vocab[old] in ("org", "sur"):
            a, b = (REAL_ORG if vocab[old] == "org" else REAL_SUR), [""]
        for _ in range(10000):
            new = rng.choice(a) + rng.choice(b)
            if new not in used and new not in vocab:
                break
        else:
            raise RuntimeError("ran out of fresh names")
        used.add(new)
        mapping[old] = new
    if not mapping:
        return doc
    pat = re.compile(r"\b(" + "|".join(sorted(mapping, key=len, reverse=True)) + r")\b")

    def walk(x):    # applied to each string, not to serialised JSON, where "\\n" hides word starts
        if isinstance(x, str):
            return pat.sub(lambda m: mapping[m.group()], x)
        if isinstance(x, list):
            return [walk(v) for v in x]
        if isinstance(x, dict):
            return {k: walk(v) for k, v in x.items()}
        return x
    out = walk(doc)
    assert not pat.search(out["text"]), "a name was left unrenamed"
    return out


def combine(pool: list[dict], k: int, tokens: int, filler: list[str], seed: int, name: str,
            style: str = "invented") -> dict:
    """Merge k base documents into one document of about `tokens` tokens.

    Names are made unique first (see _rename). Each base document keeps its paragraph order, but
    the paragraphs of different documents are interleaved, so facts about one organisation sit
    among facts about unrelated ones. Gold labels, facts and traps are concatenated. Background
    text fills the rest of the length.
    """
    rng = random.Random(f"combine:{seed}:{k}")
    used: set[str] = set()
    chosen = [_rename(d, rng, used, style) for d in rng.sample(pool, k)]
    names = [o["name"]["value"] for d in chosen for o in d["gold"]["organizations"]]
    assert len(names) == len(set(names)), "organisation names must be unique"
    for d in chosen:
        assert not verify(d["text"], d["facts"]), "renaming broke a label"
    if style == "real":
        # Rewritten articles use pronouns and surnames across paragraphs, so each stays whole.
        paras = units = [d["text"] for d in chosen]
    else:
        units = None
        queues = [d["text"].split("\n\n") for d in chosen]
        paras = []
        while any(queues):
            q = rng.choices([q for q in queues if q], weights=[len(q) for q in queues if q])[0]
            paras.append(q.pop(0))
    merged = {
        "id": name, "text": "\n\n".join(paras),
        "gold": {"organizations": [o for d in chosen for o in d["gold"]["organizations"]]},
        "facts": [f for d in chosen for f in d["facts"]],
        "traps": [t for d in chosen for t in d["traps"]],
        "main": chosen[0]["main"], "entities": chosen[0]["entities"], "writer": chosen[0].get("writer"),
        "difficulty": "hard", "split": "dev", "sources": [d["id"] for d in chosen],
    }
    out = lengthen(merged, tokens, filler, seed, strict=False, units=units) if tokens * CHARS_PER_TOKEN > len(merged["text"]) * 1.05 \
        else {**merged, "target_tokens": tokens, "approx_tokens": approx_tokens(merged["text"])}
    out["id"], out["n_sources"], out["style"] = name, k, style
    out.pop("base_id", None)
    return out
