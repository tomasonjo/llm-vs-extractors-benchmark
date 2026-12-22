"""Build results/results.json and results/RESULTS.md from the predictions under runs/.

    .venv/bin/python scripts/results.py [--set synth-all] [--leak counterfactual-all]

Everything is recomputed from preds.jsonl, so it reflects the current scorer.
"""
from __future__ import annotations

import argparse
import json
import tomllib
from pathlib import Path

from kgbench.score import score_run

LANES = {"anthropic": "LLM", "openai_compat": "LLM", "decisions": "Hosted extractor",
         "scaledown": "Hosted extractor", "landmark": "Hosted extractor", "gliner2": "Local model",
         "relex": "Local model", "gliformer": "Local model", "mock": "Baseline"}
FIELDS = ["name", "industry", "founded_year", "employee_count", "headquarters.city",
          "headquarters.country", "parent", "person", "title", "start_year", "target", "year", "price_usd"]
INF = ["classification", "implication", "arithmetic", "arithmetic_multi", "multi_hop", "multi_hop_2", "currency"]


def pct(x):
    return "–" if x is None else f"{100 * x:.0f}%"


def num(x, d=2):
    return "–" if x is None else f"{x:.{d}f}"


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def load(run_dir: Path, docs: dict, cfg: dict):
    rows = [json.loads(l) for l in (run_dir / "preds.jsonl").open()]
    sel = [docs[r["id"]] for r in rows if r["id"] in docs]
    return score_run(sel, rows, price_in=cfg.get("price_in"), price_out=cfg.get("price_out"),
                     usd_per_hour=cfg.get("usd_per_hour"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="synth-all")
    ap.add_argument("--leak", default="counterfactual-all")
    ap.add_argument("--data", default="data/synth.jsonl")
    ap.add_argument("--leak-data", default="data/counterfactual.jsonl")
    a = ap.parse_args()
    models = tomllib.loads(Path("models.toml").read_text())
    docs = {d["id"]: d for d in map(json.loads, open(a.data))}
    leak_docs = {d["id"]: d for d in map(json.loads, open(a.leak_data))} if Path(a.leak_data).exists() else {}
    runs = []
    for d in sorted(Path("runs", a.set).glob("*__*")):
        if not (d / "preds.jsonl").exists():
            continue
        name, mode = d.name.rsplit("__", 1)
        cfg = models.get(name, {})
        m = load(d, docs, cfg)
        lane = LANES.get(cfg.get("adapter"), "?")
        if mode != "infer":
            continue
        ld = Path("runs", a.leak, f"{name}__infer", "preds.jsonl")
        leak = load(ld.parent, leak_docs, cfg)["memory_leak_rate"] if ld.exists() and mode == "infer" else None
        runs.append({"model": name, "mode": mode if lane == "LLM" else "–", "lane": lane, "leak": leak, **m})
    order = {"LLM": 0, "Hosted extractor": 1, "Local model": 2, "Baseline": 3}
    runs.sort(key=lambda r: (order.get(r["lane"], 9), r["model"], r["mode"] != "infer"))
    Path("results").mkdir(exist_ok=True)
    Path(f"results/{a.set}.json").write_text(json.dumps(runs, indent=1))

    def label(r):
        return r["model"]
    n = max((r["docs"] for r in runs), default=0)
    md = [f"# Results: {a.set}\n\n{n} synthetic documents (template text), every run on the same documents. "
          "Every model is asked to extract and to infer; none is told to hold back.\n"]
    md += ["## Quality\n", table(
        ["Run", "Lane", "Stated recall", "Normalised recall", "Inferred recall", "Hallucination",
         "Decoy taken", "Spurious values / doc", "Schema valid", "Failed docs"],
        [[label(r), r["lane"], pct(r["stated_recall"]), pct(r["normalised_recall"]), pct(r["inferred_recall"]),
          pct(r["hallucination_rate"]), pct(r["decoy_taken_rate"]), num(r["spurious_values_per_doc"]),
          pct(r["schema_valid_rate"]), r.get("errors", 0)] for r in runs]), ""]
    md += ["## Stated versus inferred labelling\n",
           "Overclaim: share of inferred or unsupported values labelled `stated`. Underclaim: share of "
           "stated values labelled `inferred`. Extractors cannot label, so everything they return counts as `stated`.\n", table(
        ["Run", "Inferred answered", "Overclaim", "Underclaim", "Provenance accuracy",
         "Evidence verbatim", "Evidence supports value", "Memory leak"],
        [[label(r), pct(r["inferred_answered_rate"]), pct(r["overclaim_rate"]), pct(r["underclaim_rate"]),
          pct(r["provenance_accuracy"]), pct(r["evidence_verbatim_rate"]), pct(r["evidence_hit_rate"]),
          pct(r["leak"])] for r in runs]), ""]
    md += ["## Inferred facts by inference type (recall)\n", table(
        ["Run", *[t.replace("_", "-") for t in INF]],
        [[label(r), *[pct(r["inferred_recall_by_type"].get(t)) for t in INF]] for r in runs]), ""]
    md[-3] = "## Inferred facts by inference type (recall)\n\n" \
             "arithmetic_multi needs two or more steps; multi_hop_2 goes city to region to country; " \
             "currency converts euros with a stated rate.\n"
    chs = sorted({k for r in runs for k in r.get("by_challenge", {})})
    if chs:
        md += ["## Accuracy on specific challenges\n",
               "correction: an outdated value is given next to the right one. relocation: a former "
               "headquarters is named. succession: a predecessor is named. range: only a range is given, "
               "so the right answer is null. scaled_number: \"12.4 thousand\". passive: \"was acquired by\". "
               "cash_plus_stock: price given in two parts.\n",
               table(["Run", *chs], [[label(r), *[pct(r.get("by_challenge", {}).get(k)) for k in chs]]
                                     for r in runs]), ""]
    md += ["## Latency and cost\n",
           "Latency is wall-clock per document, measured with several requests in flight, and includes every "
           "call a model needs. API cost uses list prices in models.toml; local cost is machine time at the "
           "placeholder hourly rate with no batching.\n", table(
        ["Run", "Calls / doc", "Input tokens / doc", "Output tokens / doc", "Median s", "Mean s", "p95 s",
         "$ / 1k docs"],
        [[label(r), num(r.get("calls_per_doc"), 1), num(r.get("input_tokens_per_doc"), 0),
          num(r.get("output_tokens_per_doc"), 0), num(r.get("latency_p50_s")), num(r.get("latency_mean_s")),
          num(r.get("latency_p95_s")), num(r.get("usd_per_1k_docs"))] for r in runs]), ""]
    md += ["## Recall by field (facts the document supports)\n", table(
        ["Run", *FIELDS],
        [[label(r), *[pct(r["by_field"].get(f, {}).get("recall")) for f in FIELDS]] for r in runs]), ""]
    md += ["## Hallucination by field (value returned where the document supports none)\n", table(
        ["Run", *[f for f in FIELDS if f not in ("name", "person", "target")]],
        [[label(r), *[pct(r["by_field"].get(f, {}).get("hallucination")) for f in FIELDS
                      if f not in ("name", "person", "target")]] for r in runs]), ""]
    Path(f"results/{a.set}.md").write_text("\n".join(md))
    print(f"{len(runs)} runs -> results/{a.set}.md, results/{a.set}.json")


if __name__ == "__main__":
    main()
