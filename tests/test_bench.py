import copy

import jsonschema
import pytest

from kgbench.adapters import make_adapter
from kgbench.generate import has_token, make_dataset, verify, words
from kgbench.loader import to_cypher
from kgbench.schema import json_schema
from kgbench.score import score_run, values_match

DOCS = make_dataset(120, seed=7)
REAL = make_dataset(60, seed=7, entities="real")


def run(kind, mode, docs=DOCS):
    ad = make_adapter({"adapter": "mock", "model": kind})
    return score_run(docs, [ad.extract(d, mode).row(d["id"]) for d in docs])


def test_documents_match_their_labels():
    schema = json_schema()
    for d in DOCS + REAL:
        jsonschema.validate(d["gold"], schema)
        assert verify(d["text"], d["facts"]) == []
        for f in d["facts"]:
            if f["cls"] == "absent":
                assert f["value"] is None
            else:
                assert f["decoy"] is None
            if f["cls"] == "stated":
                assert str(f["value"]) in d["text"]
            if f["inference"] == "arithmetic":
                assert not has_token(d["text"], str(f["value"]))


def test_generation_is_deterministic():
    assert make_dataset(5, seed=7) == DOCS[:5]


def test_oracle_is_perfect():
    m = run("oracle", "infer")
    assert m["stated_recall"] == m["normalised_recall"] == m["inferred_recall"] == 1.0
    assert m["hallucination_rate"] == 0 and m["overclaim_rate"] == 0
    assert m["provenance_accuracy"] == 1.0 and m["schema_valid_rate"] == 1.0
    assert m["evidence_hit_rate"] == 1.0


def test_span_only_cannot_infer():
    m = run("span_only", "infer")
    assert m["stated_recall"] == 1.0 and m["inferred_recall"] == 0
    assert m["inferred_answered_rate"] == 0 and m["hallucination_rate"] == 0




def test_memoriser_is_caught():
    m = run("memoriser", "infer", REAL)
    assert m["overclaim_rate"] == 1.0
    assert m["hallucination_rate"] > 0.3
    assert m["memory_leak_rate"] == 1.0
    assert run("oracle", "infer", REAL)["memory_leak_rate"] == 0


def test_decoys_and_traps_are_scored():
    assert any(d["traps"] for d in DOCS) and any(f["decoy"] for d in DOCS for f in d["facts"])
    assert run("oracle", "infer")["decoy_taken_rate"] == 0
    m = run("gullible", "infer")
    assert m["decoy_taken_rate"] == 1.0 and m["stated_recall"] == 1.0
    assert 0 < m["hallucination_rate"] < 0.5 and m["spurious_values_per_doc"] > 0


def test_number_words():
    assert words(25850) == "twenty-five thousand eight hundred and fifty"
    assert words(12000) == "twelve thousand"


def test_scorer_tolerates_malformed_output():
    d = DOCS[0]
    pred = copy.deepcopy(d["gold"])
    org = pred["organizations"][0]
    org["name"] = org["name"]["value"].upper()          # bare scalar, different case
    org["executives"].append({"person": {"value": "Nobody Real", "basis": "stated", "evidence": None}})
    m = score_run([d], [{"id": d["id"], "output": pred}])
    assert m["schema_valid_rate"] == 0 and m["stated_recall"] == 1.0
    assert m["spurious_values_per_doc"] == 1
    assert score_run([d], [{"id": d["id"], "output": None}])["stated_recall"] == 0
    assert score_run([d], [])["not_run"] == 1


@pytest.mark.parametrize("fld,gold,pred,ok", [
    ("founded_year", 2009, "2009", True), ("founded_year", 2009, 2010, False),
    ("price_usd", 2_500_000_000, 2_500_000_000.0, True), ("price_usd", 340_000_000, "$340 million", False),
    ("employee_count", 1200, "1,200", True), ("industry", "renewable_energy", "Renewable Energy", True),
    ("title", "CEO", "ceo", True), ("parent", "Veltrix Systems", "veltrix systems.", True),
    ("parent", "Veltrix Systems", "Oranta Labs", False),
])
def test_values_match(fld, gold, pred, ok):
    assert values_match(fld, gold, pred) is ok


def test_loader_keeps_provenance():
    d = next(x for x in DOCS if any(f["inference"] == "implication" for f in x["facts"]))
    stmts = to_cypher(d["gold"], d["id"])
    sub = [p for c, p in stmts if "SUBSIDIARY_OF" in c and p["basis"] == "inferred"]
    assert sub
    assert not any(p.get("basis") == "inferred" for _, p in to_cypher(d["gold"], d["id"], only_stated=True))


def test_hard_set_is_verified_and_oracle_solves_it():
    from kgbench.generate import make_dataset, verify
    docs = make_dataset(25, seed=500, difficulty="hard")
    assert all(not verify(d["text"], d["facts"]) for d in docs)
    assert {f["inference"] for d in docs for f in d["facts"]} >= {"arithmetic_multi", "multi_hop_2"}
    assert {f["challenge"] for d in docs for f in d["facts"]} >= {"correction", "relocation", "succession"}
    m = run("oracle", "infer", docs)
    assert m["stated_recall"] == m["normalised_recall"] == m["inferred_recall"] == 1.0
    assert m["hallucination_rate"] == 0 and m["decoy_taken_rate"] == 0
    assert all(v == 1.0 for v in m["by_challenge"].values())
    g = run("gullible", "infer", docs)
    assert g["decoy_taken_rate"] > 0.3


def test_lengthen_keeps_labels_and_reaches_target():
    from kgbench.generate import make_dataset, verify
    from kgbench.longdoc import lengthen
    filler = [" ".join(f"Planners review routine {w} practice in general terms." for w in ("stock", "safety", "audit"))
              + f" Variant {'x' * (i % 7)} applies." for i in range(400)]
    for d in make_dataset(5, seed=700, difficulty="hard"):
        for size in (2500, 10000):
            long = lengthen(d, size, filler)
            assert long["gold"] == d["gold"] and long["facts"] == d["facts"]
            assert abs(long["approx_tokens"] - size) < size * 0.1
            assert not verify(long["text"], long["facts"])
            assert all(p in long["text"] for p in d["text"].split("\n\n"))
            assert long["positions"] == sorted(long["positions"])
            assert run("oracle", "infer", [long])["inferred_recall"] == 1.0


def test_combine_grows_information_and_keeps_names_unique():
    from kgbench.generate import make_dataset
    from kgbench.longdoc import combine
    pool = make_dataset(30, seed=900, difficulty="hard")
    filler = [f"Planners review routine practice in general terms, variant {'x' * (i % 9)}. " * 12 for i in range(300)]
    one, four = (combine(pool, k, 2500 * k, filler, 3, f"g{k}") for k in (1, 4))
    assert len(four["facts"]) > 3 * len(one["facts"]) and four["n_sources"] == 4
    names = [o["name"]["value"] for o in four["gold"]["organizations"]]
    assert len(names) == len(set(names))
    surnames = [e["person"]["value"].split()[-1] for o in four["gold"]["organizations"] for e in o["executives"]]
    assert len(surnames) == len(set(surnames))
    assert abs(four["approx_tokens"] - 10000) < 1000
    m = run("oracle", "infer", [four])
    assert m["stated_recall"] == m["inferred_recall"] == 1.0 and m["hallucination_rate"] == 0
