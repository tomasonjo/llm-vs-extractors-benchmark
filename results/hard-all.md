# Results: hard-all

300 synthetic documents (template text), every run on the same documents. Every model is asked to extract and to infer; none is told to hold back.

## Quality

| Run | Lane | Stated recall | Normalised recall | Inferred recall | Hallucination | Decoy taken | Spurious values / doc | Schema valid | Failed docs |
|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | LLM | 98% | 99% | 98% | 2% | 0% | 0.00 | 99% | 3 |
| glm-5.3-flash-prompt | LLM | 99% | 100% | 99% | 2% | 0% | 0.01 | 100% | 0 |
| haiku | LLM | 97% | 100% | 97% | 0% | 0% | 0.03 | 100% | 0 |
| luna | LLM | 97% | 100% | 94% | 0% | 0% | 0.00 | 100% | 0 |
| minimax-m3.1-flash | LLM | 99% | 100% | 98% | 5% | 1% | 0.03 | 100% | 0 |
| mistral-nano | LLM | 99% | 100% | 100% | 1% | 0% | 0.01 | 100% | 0 |
| decider | Hosted extractor | 99% | 23% | 24% | 32% | 10% | 2.21 | 11% | 0 |
| decider-flash | Hosted extractor | 86% | 39% | 15% | 21% | 10% | 2.47 | 3% | 0 |
| liquid-d1.2 | Hosted extractor | 97% | 71% | 22% | 13% | 3% | 15.66 | 2% | 0 |
| scaledown | Hosted extractor | 99% | 82% | 44% | 8% | 7% | 0.24 | 6% | 0 |
| gliformer-0.4b | Local model | 50% | 16% | 10% | 50% | 26% | 14.40 | 1% | 0 |
| gliner-relex-large | Local model | 44% | 13% | 5% | 21% | 13% | 2.81 | 2% | 0 |
| gliner2.5-base | Local model | 21% | 4% | 3% | 7% | 1% | 0.69 | 99% | 0 |
| gliner2.5-base-anchored | Local model | 22% | 4% | 4% | 11% | 1% | 2.69 | 99% | 0 |
| gullible | Baseline | 91% | 100% | 98% | 12% | 100% | 2.48 | 100% | 0 |
| span_only | Baseline | 100% | 100% | 0% | 0% | 0% | 0.00 | 100% | 0 |

## Stated versus inferred labelling

Overclaim: share of inferred or unsupported values labelled `stated`. Underclaim: share of stated values labelled `inferred`. Extractors cannot label, so everything they return counts as `stated`.

| Run | Inferred answered | Overclaim | Underclaim | Provenance accuracy | Evidence verbatim | Evidence supports value | Memory leak |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 98% | 4% | 1% | 98% | 98% | 100% | – |
| glm-5.3-flash-prompt | 99% | 8% | 1% | 98% | 98% | 100% | – |
| haiku | 97% | 17% | 1% | 96% | 99% | 100% | – |
| luna | 95% | 5% | 3% | 96% | 98% | 100% | – |
| minimax-m3.1-flash | 99% | 25% | 0% | 94% | 98% | 100% | – |
| mistral-nano | 100% | 1% | 0% | 100% | 98% | 100% | – |
| decider | 38% | 100% | 0% | 91% | 100% | 96% | – |
| decider-flash | 37% | 100% | 0% | 91% | 100% | 94% | – |
| liquid-d1.2 | 67% | 100% | 0% | 85% | 100% | 92% | – |
| scaledown | 81% | 100% | 0% | 82% | 100% | 91% | – |
| gliformer-0.4b | 59% | 100% | 0% | 81% | 100% | 65% | – |
| gliner-relex-large | 34% | 100% | 0% | 85% | 100% | 76% | – |
| gliner2.5-base | 11% | 100% | 0% | 88% | 100% | 91% | – |
| gliner2.5-base-anchored | 14% | 100% | 0% | 85% | 100% | 86% | – |
| gullible | 100% | 19% | 0% | 100% | 100% | 100% | – |
| span_only | 0% | – | 0% | 100% | 100% | 100% | – |

## Inferred facts by inference type (recall)

arithmetic_multi needs two or more steps; multi_hop_2 goes city to region to country; currency converts euros with a stated rate.

| Run | classification | implication | arithmetic | arithmetic-multi | multi-hop | multi-hop-2 | currency |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 100% | 99% | 97% | 97% | 98% | 100% | 100% |
| glm-5.3-flash-prompt | 100% | 100% | 98% | 97% | 100% | 100% | 100% |
| haiku | 99% | 100% | 96% | 92% | 98% | 91% | 100% |
| luna | 97% | 100% | 96% | 86% | 98% | 79% | 100% |
| minimax-m3.1-flash | 99% | 100% | 99% | 96% | 98% | 95% | 100% |
| mistral-nano | 100% | 100% | 99% | 100% | 99% | 100% | 100% |
| decider | 2% | 94% | 0% | 0% | 98% | 80% | 0% |
| decider-flash | 0% | 79% | 0% | 0% | 51% | 10% | 0% |
| liquid-d1.2 | 0% | 94% | 0% | 0% | 98% | 41% | 0% |
| scaledown | 3% | 77% | 97% | 33% | 74% | 10% | 97% |
| gliformer-0.4b | 0% | 46% | 0% | 0% | 30% | 21% | 0% |
| gliner-relex-large | 0% | 25% | 0% | 0% | 17% | 10% | 0% |
| gliner2.5-base | 5% | 10% | 0% | 0% | 1% | 1% | 0% |
| gliner2.5-base-anchored | 10% | 4% | 0% | 0% | 2% | 1% | 0% |
| gullible | 100% | 100% | 100% | 100% | 100% | 100% | 0% |
| span_only | 0% | 0% | 0% | 0% | 0% | 0% | 0% |

## Accuracy on specific challenges

correction: an outdated value is given next to the right one. relocation: a former headquarters is named. succession: a predecessor is named. range: only a range is given, so the right answer is null. scaled_number: "12.4 thousand". passive: "was acquired by". cash_plus_stock: price given in two parts.

| Run | cash_plus_stock | correction | passive | range | relocation | scaled_number | succession |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 100% | 99% | 100% | 100% | 99% | 98% | 99% |
| glm-5.3-flash-prompt | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| haiku | 100% | 100% | 100% | 97% | 97% | 99% | 100% |
| luna | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| minimax-m3.1-flash | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| decider | 0% | 99% | 92% | 45% | 100% | 0% | 59% |
| decider-flash | 0% | 91% | 73% | 47% | 37% | 0% | 72% |
| liquid-d1.2 | 0% | 99% | 95% | 3% | 96% | 97% | 83% |
| scaledown | 100% | 98% | 100% | 81% | 97% | 99% | 87% |
| gliformer-0.4b | 0% | 35% | 36% | 34% | 28% | 0% | 28% |
| gliner-relex-large | 0% | 23% | 44% | 44% | 17% | 0% | 19% |
| gliner2.5-base | 0% | 5% | 6% | 100% | 1% | 0% | 5% |
| gliner2.5-base-anchored | 0% | 4% | 2% | 100% | 1% | 0% | 4% |
| gullible | 100% | 0% | 100% | 100% | 0% | 100% | 100% |
| span_only | 0% | 100% | 100% | 100% | 100% | 100% | 100% |

## Latency and cost

Latency is wall-clock per document, measured with several requests in flight, and includes every call a model needs. API cost uses list prices in models.toml; local cost is machine time at the placeholder hourly rate with no batching.

| Run | Calls / doc | Input tokens / doc | Output tokens / doc | Median s | Mean s | p95 s | $ / 1k docs |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 1.0 | 2399 | 14321 | 86.27 | 86.20 | 134.56 | 17.91 |
| glm-5.3-flash-prompt | 1.0 | 2445 | 10178 | 61.00 | 67.33 | 126.40 | 5.46 |
| haiku | 1.0 | 3488 | 3430 | 11.29 | 11.32 | 14.55 | 2.06 |
| luna | 1.0 | 1803 | 1852 | 9.26 | 9.43 | 12.43 | 1.11 |
| minimax-m3.1-flash | 1.0 | 1236 | 5000 | 25.27 | 28.44 | 53.31 | 3.19 |
| mistral-nano | 1.0 | 2423 | 9331 | 28.40 | 30.50 | 55.02 | 3.05 |
| decider | 8.5 | 7443 | 50 | 1.96 | 2.00 | 2.74 | 0.15 |
| decider-flash | 8.3 | 7295 | 49 | 1.38 | 1.42 | 1.90 | 0.07 |
| liquid-d1.2 | 10.5 | 15120 | 0 | 2.40 | 2.51 | 3.71 | 0.30 |
| scaledown | 1.0 | 1018 | 0 | 32.19 | 33.18 | 58.14 | 0.04 |
| gliformer-0.4b | 1.0 | 0 | 0 | 1.12 | 1.13 | 1.44 | 0.25 |
| gliner-relex-large | 1.0 | 0 | 0 | 0.52 | 0.52 | 0.67 | 0.12 |
| gliner2.5-base | 1.0 | 0 | 0 | 0.24 | 0.25 | 0.30 | 0.05 |
| gliner2.5-base-anchored | 1.0 | 0 | 0 | 0.29 | 0.32 | 0.45 | 0.07 |
| gullible | 1.0 | 0 | 0 | 0.00 | 0.00 | 0.00 | – |
| span_only | 1.0 | 0 | 0 | 0.00 | 0.00 | 0.00 | – |

## Recall by field (facts the document supports)

| Run | name | industry | founded_year | employee_count | headquarters.city | headquarters.country | parent | person | title | start_year | target | year | price_usd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | 99% | 99% | 99% | 99% | 99% | 99% | 99% | 94% | 99% | 95% | 99% | 99% | 99% |
| glm-5.3-flash-prompt | 100% | 100% | 99% | 100% | 100% | 100% | 100% | 96% | 100% | 96% | 100% | 100% | 100% |
| haiku | 100% | 100% | 97% | 98% | 98% | 98% | 100% | 92% | 100% | 91% | 100% | 100% | 100% |
| luna | 100% | 100% | 94% | 99% | 100% | 96% | 100% | 90% | 98% | 90% | 100% | 100% | 100% |
| minimax-m3.1-flash | 100% | 100% | 98% | 99% | 100% | 99% | 100% | 98% | 99% | 99% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 97% | 100% | 98% | 100% | 100% | 100% |
| decider | 100% | 36% | 65% | 41% | 100% | 96% | 94% | 100% | 47% | 75% | 94% | 75% | 0% |
| decider-flash | 100% | 37% | 65% | 25% | 49% | 55% | 82% | 94% | 62% | 71% | 84% | 65% | 0% |
| liquid-d1.2 | 99% | 37% | 65% | 60% | 98% | 90% | 96% | 96% | 66% | 69% | 97% | 75% | 61% |
| scaledown | 99% | 39% | 79% | 86% | 98% | 80% | 85% | 99% | 68% | 96% | 100% | 95% | 99% |
| gliformer-0.4b | 95% | 18% | 24% | 15% | 30% | 33% | 46% | 44% | 26% | 26% | 66% | 27% | 0% |
| gliner-relex-large | 98% | 10% | 22% | 13% | 26% | 24% | 40% | 32% | 17% | 10% | 61% | 42% | 0% |
| gliner2.5-base | 65% | 11% | 5% | 1% | 2% | 1% | 11% | 14% | 6% | 1% | 61% | 5% | 0% |
| gliner2.5-base-anchored | 78% | 17% | 6% | 0% | 5% | 2% | 8% | 10% | 4% | 1% | 43% | 1% | 0% |
| gullible | 100% | 100% | 73% | 90% | 61% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 90% |
| span_only | 100% | 49% | 65% | 77% | 100% | 69% | 36% | 100% | 77% | 75% | 100% | 79% | 63% |

## Hallucination by field (value returned where the document supports none)

| Run | industry | founded_year | employee_count | headquarters.city | headquarters.country | parent | title | start_year | year | price_usd |
|---|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | 19% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| glm-5.3-flash-prompt | 17% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| haiku | 0% | 0% | 1% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| luna | 2% | 0% | 0% | 0% | 0% | 0% | 0% | 1% | 0% | 0% |
| minimax-m3.1-flash | 31% | 0% | 4% | 0% | 1% | 0% | 13% | 3% | 0% | 0% |
| mistral-nano | 8% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| decider | 35% | 21% | 36% | 55% | 66% | 11% | 7% | 34% | 10% | 0% |
| decider-flash | 6% | 7% | 18% | 33% | 33% | 14% | 87% | 39% | 0% | 0% |
| liquid-d1.2 | 1% | 1% | 26% | 35% | 15% | 0% | 89% | 6% | 0% | 0% |
| scaledown | 0% | 4% | 12% | 4% | 1% | 1% | 97% | 29% | 2% | 0% |
| gliformer-0.4b | 44% | 62% | 59% | 58% | 49% | 38% | 45% | 42% | 64% | 45% |
| gliner-relex-large | 24% | 12% | 20% | 22% | 19% | 26% | 22% | 9% | 41% | 38% |
| gliner2.5-base | 17% | 2% | 1% | 2% | 0% | 19% | 20% | 3% | 0% | 0% |
| gliner2.5-base-anchored | 34% | 9% | 1% | 9% | 2% | 21% | 6% | 1% | 0% | 0% |
| gullible | 0% | 14% | 7% | 18% | 18% | 0% | 0% | 49% | 0% | 49% |
| span_only | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
