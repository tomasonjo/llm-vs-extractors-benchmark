from __future__ import annotations

import argparse
import json
import os
import sys
import tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import generate as gen
from .adapters import Result, make_adapter
from .schema import json_schema
from .score import score_run, to_markdown


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


def load_dotenv(path: str = ".env") -> None:
    """Set variables from a .env file in the working directory. Variables already in the
    environment win. Values are never printed."""
    f = Path(path)
    if not f.is_file():
        return
    for line in f.read_text().splitlines():
        line = line.strip().removeprefix("export ").strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1]
        if k.strip() and v:
            os.environ.setdefault(k.strip(), v)


def cmd_models(a) -> None:
    """List configured models and whether their credentials are present (names only)."""
    local = {"mock", "gliner2", "relex", "gliformer"}
    for name, cfg in load_models(a.models).items():
        if cfg["adapter"] in local:
            status = "local"
        else:
            env = cfg.get("api_key_env") or "ANTHROPIC_API_KEY"
            status = f"{env} {'set' if os.environ.get(env) else 'MISSING'}"
        print(f"{name:28} {cfg['adapter']:14} {status}")


def load_models(path: str) -> dict:
    return tomllib.loads(Path(path).read_text())


def cmd_generate(a) -> None:
    docs = gen.make_dataset(a.n, a.seed, a.entities, a.difficulty)
    write_jsonl(Path(a.out), docs)
    print(f"wrote {len(docs)} documents to {a.out}")
    print(json.dumps(gen.stats(docs), indent=2))


def cmd_lengthen(a) -> None:
    from .longdoc import lengthen
    docs = read_jsonl(Path(a.data))
    if a.split != "all":
        docs = [d for d in docs if d.get("split", "test") == a.split]
    docs = docs[: a.n] if a.n else docs
    filler = [r["text"] for r in read_jsonl(Path(a.filler))]
    out = [lengthen(d, a.tokens, filler, a.seed) for d in docs]
    write_jsonl(Path(a.out), out)
    sizes = sorted(d["approx_tokens"] for d in out)
    print(f"{len(out)} documents -> {a.out}; about {sizes[len(sizes) // 2]} tokens each "
          f"({sizes[0]} to {sizes[-1]})")


def cmd_combine(a) -> None:
    from .longdoc import combine
    pool = read_jsonl(Path(a.data))
    filler = [r["text"] for r in read_jsonl(Path(a.filler))]
    out = [combine(pool, a.sources, a.tokens, filler, a.seed + i, f"{a.prefix}-{a.tokens}-{i:03d}", a.style)
           for i in range(a.n)]
    write_jsonl(Path(a.out), out)
    sizes = sorted(d["approx_tokens"] for d in out)
    orgs = sum(len(d["gold"]["organizations"]) for d in out) / len(out)
    facts = sum(len(d["facts"]) for d in out) / len(out)
    print(f"{len(out)} documents -> {a.out}; about {sizes[len(sizes) // 2]} tokens, "
          f"{orgs:.0f} organisations and {facts:.0f} scored facts each")


def cmd_stats(a) -> None:
    print(json.dumps(gen.stats(read_jsonl(Path(a.data))), indent=2))


def cmd_rewrite(a) -> None:
    from .writer import rewrite
    docs = read_jsonl(Path(a.data))
    with ThreadPoolExecutor(a.workers) as pool:
        out = list(pool.map(lambda d: rewrite(d, model=a.model), docs))
    write_jsonl(Path(a.out), out)
    fallback = sum(d["writer"] == "template_fallback" for d in out)
    print(f"rewrote {len(out) - fallback}/{len(out)} documents; {fallback} kept their template text")


def cmd_run(a) -> None:
    cfg = load_models(a.models)[a.model]
    docs = [d for d in read_jsonl(Path(a.data)) if a.split == "all" or d.get("split") == a.split][: a.limit]
    out_dir = Path(a.out) / f"{Path(a.data).stem}-{a.split}" / f"{a.model}__{a.mode}"
    preds = out_dir / "preds.jsonl"
    done = {r["id"]: r for r in read_jsonl(preds)} if preds.exists() and not a.force else {}
    adapter = make_adapter(cfg)

    def one(doc):
        if doc["id"] in done and not done[doc["id"]].get("error"):
            return done[doc["id"]]
        try:
            return adapter.extract(doc, a.mode).row(doc["id"])
        except Exception as e:  # keep the run going; failures are counted in the metrics
            return Result(error=f"{type(e).__name__}: {e}").row(doc["id"])

    with ThreadPoolExecutor(a.workers) as pool:
        rows = list(pool.map(one, docs))
    write_jsonl(preds, rows)
    (out_dir / "meta.json").write_text(json.dumps({"model": a.model, "mode": a.mode, "config": cfg}, indent=2))
    metrics = score_run(docs, rows, price_in=cfg.get("price_in"), price_out=cfg.get("price_out"),
                        usd_per_hour=cfg.get("usd_per_hour"))
    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2))
    print(to_markdown([(a.model, metrics)]))
    if metrics.get("errors"):
        print(f"\n{metrics['errors']} documents failed; first error: "
              + next(r["error"] for r in rows if r.get("error")), file=sys.stderr)


def cmd_report(a) -> None:
    results = []
    for m in sorted(Path(a.runs).glob("*/*/metrics.json")):
        results.append((f"{m.parent.parent.name} / {m.parent.name.replace('__', ' / ')}",
                        json.loads(m.read_text())))
    print(to_markdown(results) if results else "no runs found")


def cmd_schema(a) -> None:
    print(json.dumps(json_schema(), indent=2))


def cmd_load(a) -> None:
    from .loader import load
    n = load(read_jsonl(Path(a.file)), a.uri, a.user, os.environ["NEO4J_PASSWORD"],
             a.database, a.only_stated)
    print(f"ran {n} statements")


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="kgbench")
    sub = p.add_subparsers(required=True)

    s = sub.add_parser("models", help="list configured models and whether their API key is set")
    s.add_argument("--models", default="models.toml")
    s.set_defaults(fn=cmd_models)

    s = sub.add_parser("generate", help="build a synthetic dataset from seeded fictional graphs")
    s.add_argument("--n", type=int, default=300)
    s.add_argument("--seed", type=int, default=0)
    s.add_argument("--difficulty", choices=["standard", "hard"], default="standard",
                   help="'hard' adds multi-step inference, corrections, look-alike names and distractors")
    s.add_argument("--entities", choices=["fictional", "real"], default="fictional",
                   help="'real' builds the counterfactual set that measures memory leakage")
    s.add_argument("--out", default="data/synth.jsonl")
    s.set_defaults(fn=cmd_generate)

    s = sub.add_parser("lengthen", help="pad documents with background text to a target length")
    s.add_argument("--data", default="data/hard.jsonl")
    s.add_argument("--filler", default="data/filler.jsonl")
    s.add_argument("--tokens", type=int, required=True, help="approximate target length in tokens")
    s.add_argument("--split", choices=["dev", "test", "all"], default="dev")
    s.add_argument("--n", type=int, default=0)
    s.add_argument("--seed", type=int, default=0)
    s.add_argument("--out", required=True)
    s.set_defaults(fn=cmd_lengthen)

    s = sub.add_parser("combine", help="merge several documents into one, so information grows with length")
    s.add_argument("--data", default="data/hard.jsonl")
    s.add_argument("--filler", default="data/filler.jsonl")
    s.add_argument("--style", choices=["invented", "real"], default="invented",
                   help="real: ordinary company and person names, articles kept whole (use with rewritten prose)")
    s.add_argument("--prefix", default="grow")
    s.add_argument("--sources", type=int, required=True, help="base documents merged into each document")
    s.add_argument("--tokens", type=int, required=True, help="approximate target length in tokens")
    s.add_argument("--n", type=int, default=30)
    s.add_argument("--seed", type=int, default=0)
    s.add_argument("--out", required=True)
    s.set_defaults(fn=cmd_combine)

    s = sub.add_parser("rewrite", help="rewrite template documents into natural prose with an LLM")
    s.add_argument("--data", default="data/synth.jsonl")
    s.add_argument("--out", default="data/synth_prose.jsonl")
    s.add_argument("--model", default="claude-opus-5-5")
    s.add_argument("--workers", type=int, default=4)
    s.set_defaults(fn=cmd_rewrite)

    s = sub.add_parser("run", help="run one model and score it")
    s.add_argument("--model", required=True)
    s.add_argument("--mode", choices=["infer"], default="infer", help=argparse.SUPPRESS)
    s.add_argument("--data", default="data/synth.jsonl")
    s.add_argument("--models", default="models.toml")
    s.add_argument("--out", default="runs")
    s.add_argument("--limit", type=int, default=None)
    s.add_argument("--split", choices=["dev", "test", "all"], default="test",
                   help="tune prompts and thresholds on dev; report test")
    s.add_argument("--workers", type=int, default=4)
    s.add_argument("--force", action="store_true", help="ignore cached predictions")
    s.set_defaults(fn=cmd_run)

    s = sub.add_parser("stats", help="dataset card: class mix, inference types, decoys, traps")
    s.add_argument("--data", default="data/synth.jsonl")
    s.set_defaults(fn=cmd_stats)

    s = sub.add_parser("report", help="compare all scored runs")
    s.add_argument("--runs", default="runs")
    s.set_defaults(fn=cmd_report)

    s = sub.add_parser("schema", help="print the JSON Schema models must follow")
    s.set_defaults(fn=cmd_schema)

    s = sub.add_parser("load", help="load gold or predicted JSON into Neo4j (needs NEO4J_PASSWORD)")
    s.add_argument("--file", required=True, help="a dataset or preds.jsonl file")
    s.add_argument("--uri", default="bolt://localhost:7687")
    s.add_argument("--user", default="neo4j")
    s.add_argument("--database", default=None)
    s.add_argument("--only-stated", action="store_true")
    s.set_defaults(fn=cmd_load)

    a = p.parse_args(argv)
    load_dotenv()
    a.fn(a)


if __name__ == "__main__":
    main()
