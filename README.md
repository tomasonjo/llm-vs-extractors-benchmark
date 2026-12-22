# kgbench

Benchmark for extracting a **schema-bound graph as JSON** from text, built to separate
knowledge a model *extracted* from knowledge it *inferred* (or made up).

Models return one JSON document shaped like the graph schema (organisations, headquarters,
executives, acquisitions, parent company; see `src/kgbench/schema.py`). Every leaf is
`{"value", "basis", "evidence"}` with `basis` one of `stated`, `inferred`, `absent`.

## How the data is labelled

Documents are generated from seeded fictional graphs, so every fact has an exact support class:

| Class | Meaning | Example |
|---|---|---|
| stated | one span gives the value | "founded in 1989" |
| normalised | stated but reformatted | "25,850" → 25850, "chief operating officer" → COO |
| inferred | entailed, never written | arithmetic, classification, implication, multi-hop |
| absent | not derivable; gold is null | a withheld founding year |

`verify()` checks every document in code: required strings are present, withheld and
derived values never appear. Entities are fictional, so world knowledge cannot help.
Phrasing varies per fact, organisations are sometimes referred to as "The company" and people
by surname, and numbers can be spelled out. Two kinds of hard negative are included:

- **Decoys**: an absent fact with a tempting value of the right type nearby (a sales office
  when the headquarters is withheld, the year someone joined as a trainee, a target's revenue
  when the deal price is undisclosed).
- **Traps**: a collapsed acquisition, or a quoted analyst who is not an executive.

Documents carry a `split` (20% dev, 80% test): tune prompts and thresholds on dev, report test.
`kgbench stats` prints the dataset card.

The `--entities real` set uses real company names with altered or withheld facts; an answer
that matches reality instead of the document is counted as memory leakage.

## Quick start

```bash
uv venv && uv pip install --python .venv/bin/python -e ".[dev]"
.venv/bin/pytest -q
.venv/bin/kgbench generate --n 300 --out data/synth.jsonl
.venv/bin/kgbench generate --n 100 --entities real --out data/counterfactual.jsonl
.venv/bin/kgbench run --model span_only      # offline baseline
.venv/bin/kgbench stats
.venv/bin/kgbench run --model haiku
.venv/bin/kgbench report
```

Models are configured in `models.toml`. Credentials come from the environment
(`ant auth login` or `ANTHROPIC_API_KEY` for Claude; `OPENAI_API_KEY` and `MISTRAL_API_KEY` for those vendors;
`FIREWORKS_API_KEY` for DeepSeek, GLM and MiniMax, which are served by Fireworks).

`kgbench rewrite` has a stronger model (default `claude-opus-5-5`, not on the leaderboard)
turn the template text into natural prose. Each rewrite is re-verified and falls back to the
template text if it breaks a label.

## Datasets and results in this repository

`data/` holds the sets used in the write-up, and `results/` the scored tables for each
(`results/<set>-all.md`). Raw model outputs are not included.

| Set | What it is |
|---|---|
| `synth`, `hard` | standard and hard documents of about 550 tokens |
| `long-2500`, `long-10000`, `long-50000` | hard documents padded with filler text to the given size |
| `real-2500`, `real-10000`, `real-50000` | several company articles merged into one document (4, 17 and 87 companies) |
| `real50k-1art`, `real50k-4art` | 50,000-token documents holding 4 and 17 companies, to separate length from load |

Run one model on one set and rebuild its table:

```bash
.venv/bin/kgbench run --model mistral-nano --data data/real-10000.jsonl --split all --workers 6
.venv/bin/python scripts/results.py --set real-10000-all --data data/real-10000.jsonl --leak none
```

Keys can be exported or put in a `.env` file in this folder. A run caches its predictions under
`runs/` and repeats only the documents that failed, unless `--force` is given.

## Metrics

| Metric | Meaning |
|---|---|
| Stated / Normalised / Inferred recall | correct values per support class |
| Inferred answered | share of inferred facts given any value |
| Hallucination | non-null answers where the document supports nothing |
| Decoy taken | a decoy value or trap turned into a graph fact |
| Overclaim | inferred or unsupported values labelled `stated` |
| Provenance accuracy | `basis` label matches the gold class |
| Evidence verbatim | the quoted evidence really occurs in the document |
| Memory leak (metrics.json) | answers matching the real world instead of the document |
| $ / 1k docs, latency | from billed tokens and `models.toml` prices |

Every model gets the same task: extract what is stated, infer what follows, and label which is
which. Models are never told to hold back. Extractors cannot label, so their values all count as `stated`.

Offline baselines: `oracle` (ceiling), `span_only` (ceiling for a pure span extractor),
`gullible` (takes every decoy and trap),
`memoriser` (answers from memory, labels everything stated).

## Loading into Neo4j

```bash
uv pip install --python .venv/bin/python -e ".[neo4j]"
NEO4J_PASSWORD=... .venv/bin/kgbench load --file runs/synth-test/haiku__infer/preds.jsonl
```

Relationships carry `basis`, and properties get a `<prop>_basis` twin, so stated and inferred
knowledge stay separable in the graph. `--only-stated` loads stated values only.

## Hosted extractors

| `models.toml` entry | Service | How the nested graph is obtained | Key |
|---|---|---|---|
| `landmark` | Landbase Landmark-1 | one call, three lists of flat records | `LANDMARK_API_KEY` |
| `decider`, `decider-flash` | Perplexity's own API | 1 call for organisations, then 1 to 2 per organisation | `PERPLEXITY_API_KEY` |
| `liquid-d1.2` | Liquid's own API | same multi-call flow | `LIQUID_API_KEY` |
| `scaledown` | ScaleDown's own API | one call, three lists of flat records | `SCALEDOWN_API_KEY` |
| `decider-openrouter`, `liquid-d1.2-openrouter`, `scaledown-openrouter`, `clairic` | OpenRouter Decisions API | 1 call for organisations, then 1 to 2 per organisation | `OPENROUTER_API_KEY` |
| `schematron-small`, `schematron-turbo` | Inference.net | one call with the full JSON Schema, no instructions | `INFERENCE_API_KEY` |

Things to keep in mind when reading their scores:

- They take no instructions about inference; whatever they return is scored as is.
- Landmark and the decision models return found values only, so every value is labelled
  `stated` and inferred recall is expected to be near zero. Schematron fills `basis` itself.
- None of them has an enum type except Schematron. Returned text is mapped to the enum only
  when it equals a value or its initials ("chief executive officer" to CEO); see `assemble.py`.
- Decider and ScaleDown have no number type: a price written as "$490 million" will not parse.
- Multi-call adapters sum tokens and report `calls_per_doc`.

The adapter tests run against fake servers that answer in the documented response shapes.
They have not been run against the live services.

## Local GLiNER-family models

```bash
uv pip install --python .venv/bin/python -e ".[gliner]"
.venv/bin/kgbench run --model gliner2.5-base --split dev --workers 1
```

| `models.toml` entry | Model | How the graph is obtained |
|---|---|---|
| `gliner2.5-base`, `gliner2.5-base-anchored` | `fastino/gliner2.5-base-v1` | three flat record types via structure extraction; the anchored variant ties each record to its key field |
| `gliner-relex-large` | `knowledgator/gliner-relex-large-v1.0` | typed entities plus triples, each triple mapped to one schema field |
| `gliformer-0.4b` | `knowledgator/gliformer-0.4b-v1.5` | three flat record types via its structuring head |

- Weights download from Hugging Face on first use (GLiFormer is the largest).
- `torch` is pinned below 2.16 because the `gliner` package still imports `torch.jit.script`.
- Use `--workers 1`: the model runs one document at a time.
- Cost is latency times `usd_per_hour` in `models.toml`, a placeholder to replace with your
  machine's price. It assumes no batching, so it overstates the cost of a tuned deployment.
- NER-only models such as `urchade/gliner_medium-v2.1` are not included: they return typed
  spans with no links between them, so they cannot fill the graph schema on their own.
- As with the hosted extractors, every value is labelled `stated`.

## Not built yet

- A hand-labelled set of real documents to confirm the synthetic results transfer.
- Batched inference for the local models.
