# Results: long-10000-all

60 synthetic documents (template text), every run on the same documents. Every model is asked to extract and to infer; none is told to hold back.

## Quality

| Run | Lane | Stated recall | Normalised recall | Inferred recall | Hallucination | Decoy taken | Spurious values / doc | Schema valid | Failed docs |
|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | LLM | 97% | 100% | 98% | 3% | 0% | 0.00 | 98% | 1 |
| glm-5.3-flash-prompt | LLM | 99% | 100% | 100% | 1% | 0% | 0.00 | 100% | 0 |
| haiku | LLM | 96% | 100% | 96% | 0% | 0% | 0.08 | 100% | 0 |
| luna | LLM | 97% | 100% | 94% | 1% | 0% | 0.00 | 100% | 0 |
| minimax-m3.1-flash | LLM | 99% | 100% | 98% | 7% | 2% | 0.10 | 100% | 0 |
| mistral-nano | LLM | 99% | 100% | 99% | 1% | 0% | 0.00 | 100% | 0 |
| decider | Hosted extractor | 98% | 26% | 22% | 34% | 16% | 2.43 | 8% | 0 |
| decider-flash | Hosted extractor | 80% | 38% | 14% | 19% | 12% | 2.15 | 5% | 0 |
| liquid-d1.2 | Hosted extractor | 93% | 69% | 20% | 17% | 3% | 19.03 | 2% | 0 |
| scaledown | Hosted extractor | 93% | 81% | 38% | 11% | 9% | 0.32 | 15% | 1 |
| gliformer-0.4b | Local model | 67% | 28% | 11% | 68% | 35% | 10.77 | 0% | 0 |
| gliner-relex-large | Local model | 75% | 29% | 6% | 52% | 42% | 84.30 | 0% | 0 |
| gliner2.5-base | Local model | 60% | 25% | 14% | 57% | 28% | 11.05 | 3% | 0 |

## Stated versus inferred labelling

Overclaim: share of inferred or unsupported values labelled `stated`. Underclaim: share of stated values labelled `inferred`. Extractors cannot label, so everything they return counts as `stated`.

| Run | Inferred answered | Overclaim | Underclaim | Provenance accuracy | Evidence verbatim | Evidence supports value | Memory leak |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 98% | 4% | 3% | 97% | 98% | 100% | – |
| glm-5.3-flash-prompt | 100% | 8% | 1% | 98% | 98% | 100% | – |
| haiku | 97% | 25% | 0% | 95% | 99% | 100% | – |
| luna | 95% | 7% | 4% | 96% | 98% | 100% | – |
| minimax-m3.1-flash | 100% | 29% | 0% | 93% | 98% | 100% | – |
| mistral-nano | 99% | 1% | 0% | 100% | 99% | 100% | – |
| decider | 36% | 100% | 0% | 91% | 100% | 96% | – |
| decider-flash | 35% | 100% | 0% | 91% | 100% | 95% | – |
| liquid-d1.2 | 71% | 100% | 0% | 85% | 100% | 91% | – |
| scaledown | 74% | 100% | 0% | 84% | 100% | 92% | – |
| gliformer-0.4b | 86% | 100% | 0% | 80% | 100% | 64% | – |
| gliner-relex-large | 68% | 100% | 0% | 84% | 100% | 75% | – |
| gliner2.5-base | 73% | 100% | 0% | 81% | 100% | 71% | – |

## Inferred facts by inference type (recall)

arithmetic_multi needs two or more steps; multi_hop_2 goes city to region to country; currency converts euros with a stated rate.

| Run | classification | implication | arithmetic | arithmetic-multi | multi-hop | multi-hop-2 | currency |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 99% | 98% | 96% | 96% | 100% | 100% | 100% |
| glm-5.3-flash-prompt | 100% | 100% | 97% | 100% | 100% | 100% | 100% |
| haiku | 99% | 100% | 96% | 88% | 95% | 100% | 100% |
| luna | 96% | 100% | 96% | 88% | 95% | 81% | 100% |
| minimax-m3.1-flash | 99% | 100% | 100% | 92% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 99% | 98% | 100% | 100% | 100% |
| decider | 2% | 86% | 0% | 0% | 100% | 67% | 0% |
| decider-flash | 0% | 78% | 0% | 0% | 45% | 19% | 0% |
| liquid-d1.2 | 0% | 95% | 0% | 0% | 95% | 33% | 0% |
| scaledown | 2% | 90% | 80% | 23% | 64% | 10% | 62% |
| gliformer-0.4b | 0% | 67% | 0% | 0% | 9% | 19% | 0% |
| gliner-relex-large | 0% | 29% | 0% | 0% | 18% | 14% | 0% |
| gliner2.5-base | 20% | 38% | 0% | 0% | 14% | 29% | 0% |

## Accuracy on specific challenges

correction: an outdated value is given next to the right one. relocation: a former headquarters is named. succession: a predecessor is named. range: only a range is given, so the right answer is null. scaled_number: "12.4 thousand". passive: "was acquired by". cash_plus_stock: price given in two parts.

| Run | cash_plus_stock | correction | passive | range | relocation | scaled_number | succession |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 100% | 100% | 96% | 100% | 100% | 100% | 99% |
| glm-5.3-flash-prompt | 100% | 100% | 100% | 100% | 98% | 100% | 100% |
| haiku | 100% | 100% | 96% | 100% | 94% | 100% | 100% |
| luna | 100% | 100% | 100% | 100% | 98% | 100% | 100% |
| minimax-m3.1-flash | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| decider | 0% | 100% | 93% | 33% | 98% | 0% | 59% |
| decider-flash | 0% | 90% | 70% | 50% | 29% | 0% | 67% |
| liquid-d1.2 | 0% | 100% | 96% | 6% | 82% | 100% | 76% |
| scaledown | 100% | 90% | 96% | 72% | 92% | 93% | 80% |
| gliformer-0.4b | 0% | 25% | 85% | 17% | 45% | 3% | 50% |
| gliner-relex-large | 0% | 35% | 78% | 0% | 53% | 0% | 70% |
| gliner2.5-base | 0% | 29% | 52% | 22% | 11% | 3% | 45% |

## Latency and cost

Latency is wall-clock per document, measured with several requests in flight, and includes every call a model needs. API cost uses list prices in models.toml; local cost is machine time at the placeholder hourly rate with no batching.

| Run | Calls / doc | Input tokens / doc | Output tokens / doc | Median s | Mean s | p95 s | $ / 1k docs |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 1.0 | 8971 | 16843 | 109.59 | 109.47 | 171.34 | 22.90 |
| glm-5.3-flash-prompt | 1.0 | 9038 | 12190 | 68.87 | 77.54 | 188.93 | 7.45 |
| haiku | 1.0 | 14507 | 3663 | 12.28 | 12.33 | 16.64 | 3.28 |
| luna | 1.0 | 8356 | 1813 | 9.55 | 9.47 | 11.57 | 1.74 |
| minimax-m3.1-flash | 1.0 | 7734 | 6128 | 32.17 | 34.10 | 65.82 | 4.84 |
| mistral-nano | 1.0 | 9107 | 10889 | 33.28 | 36.57 | 58.23 | 4.22 |
| decider | 8.4 | 63123 | 50 | 6.77 | 7.06 | 9.17 | 1.26 |
| decider-flash | 8.1 | 61018 | 49 | 2.61 | 2.62 | 3.42 | 0.61 |
| liquid-d1.2 | 11.1 | 91981 | 0 | 4.81 | 4.96 | 7.65 | 1.84 |
| scaledown | 1.0 | 7543 | 0 | 23.77 | 26.90 | 57.95 | 0.30 |
| gliformer-0.4b | 31.9 | 0 | 0 | 14.87 | 14.92 | 15.82 | 3.31 |
| gliner-relex-large | 31.9 | 0 | 0 | 8.58 | 8.64 | 9.00 | 1.92 |
| gliner2.5-base | 31.9 | 0 | 0 | 4.56 | 4.56 | 4.79 | 1.01 |

## Recall by field (facts the document supports)

| Run | name | industry | founded_year | employee_count | headquarters.city | headquarters.country | parent | person | title | start_year | target | year | price_usd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | 98% | 99% | 99% | 99% | 100% | 99% | 99% | 94% | 99% | 94% | 99% | 98% | 98% |
| glm-5.3-flash-prompt | 100% | 100% | 100% | 100% | 99% | 100% | 100% | 96% | 100% | 96% | 100% | 100% | 100% |
| haiku | 100% | 99% | 97% | 96% | 97% | 97% | 100% | 91% | 100% | 91% | 99% | 98% | 98% |
| luna | 100% | 99% | 96% | 99% | 99% | 96% | 100% | 91% | 98% | 90% | 100% | 100% | 100% |
| minimax-m3.1-flash | 100% | 100% | 97% | 99% | 100% | 100% | 100% | 98% | 99% | 99% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 99% | 100% | 100% | 100% | 100% | 96% | 100% | 96% | 100% | 100% | 100% |
| decider | 100% | 37% | 65% | 41% | 99% | 96% | 86% | 100% | 51% | 78% | 87% | 74% | 0% |
| decider-flash | 100% | 34% | 63% | 20% | 37% | 42% | 81% | 93% | 61% | 70% | 82% | 67% | 0% |
| liquid-d1.2 | 99% | 38% | 65% | 56% | 90% | 88% | 97% | 89% | 63% | 68% | 94% | 80% | 55% |
| scaledown | 97% | 38% | 72% | 76% | 94% | 79% | 92% | 90% | 68% | 85% | 98% | 95% | 91% |
| gliformer-0.4b | 100% | 13% | 20% | 9% | 47% | 48% | 69% | 74% | 46% | 54% | 90% | 64% | 0% |
| gliner-relex-large | 100% | 7% | 33% | 16% | 66% | 60% | 49% | 82% | 56% | 50% | 91% | 67% | 0% |
| gliner2.5-base | 99% | 25% | 25% | 10% | 26% | 44% | 38% | 68% | 48% | 50% | 66% | 41% | 0% |

## Hallucination by field (value returned where the document supports none)

| Run | industry | founded_year | employee_count | headquarters.city | headquarters.country | parent | title | start_year | year | price_usd |
|---|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | 25% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| glm-5.3-flash-prompt | 11% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| haiku | 0% | 0% | 1% | 1% | 0% | 0% | 0% | 0% | 0% | 0% |
| luna | 6% | 0% | 1% | 2% | 0% | 0% | 0% | 0% | 0% | 0% |
| minimax-m3.1-flash | 51% | 1% | 1% | 1% | 4% | 0% | 5% | 2% | 0% | 0% |
| mistral-nano | 7% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| decider | 18% | 32% | 33% | 52% | 71% | 22% | 14% | 36% | 14% | 0% |
| decider-flash | 3% | 4% | 11% | 40% | 30% | 16% | 73% | 35% | 0% | 0% |
| liquid-d1.2 | 1% | 3% | 31% | 54% | 22% | 0% | 82% | 3% | 0% | 0% |
| scaledown | 1% | 13% | 14% | 12% | 5% | 2% | 82% | 23% | 10% | 0% |
| gliformer-0.4b | 80% | 78% | 86% | 60% | 47% | 60% | 73% | 65% | 90% | 42% |
| gliner-relex-large | 60% | 48% | 82% | 47% | 19% | 53% | 77% | 27% | 71% | 62% |
| gliner2.5-base | 93% | 45% | 79% | 46% | 26% | 64% | 77% | 41% | 24% | 38% |
