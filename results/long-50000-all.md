# Results: long-50000-all

60 synthetic documents (template text), every run on the same documents. Every model is asked to extract and to infer; none is told to hold back.

## Quality

| Run | Lane | Stated recall | Normalised recall | Inferred recall | Hallucination | Decoy taken | Spurious values / doc | Schema valid | Failed docs |
|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | LLM | 95% | 96% | 97% | 2% | 0% | 0.00 | 97% | 2 |
| glm-5.3-flash-prompt | LLM | 100% | 100% | 100% | 2% | 0% | 0.02 | 98% | 0 |
| haiku | LLM | 95% | 97% | 82% | 0% | 0% | 0.05 | 98% | 0 |
| luna | LLM | 96% | 100% | 93% | 1% | 1% | 0.00 | 100% | 0 |
| minimax-m3.1-flash | LLM | 100% | 100% | 99% | 11% | 1% | 0.05 | 100% | 0 |
| mistral-nano | LLM | 99% | 100% | 100% | 2% | 0% | 0.00 | 100% | 0 |
| decider | Hosted extractor | 97% | 21% | 21% | 35% | 19% | 3.00 | 8% | 0 |
| decider-flash | Hosted extractor | 74% | 34% | 13% | 15% | 9% | 2.55 | 5% | 0 |
| liquid-d1.2 | Hosted extractor | 88% | 63% | 19% | 16% | 1% | 19.68 | 0% | 0 |
| scaledown | Hosted extractor | 97% | 84% | 41% | 11% | 10% | 0.37 | 8% | 0 |
| gliformer-0.4b | Local model | 67% | 23% | 6% | 70% | 27% | 22.40 | 0% | 0 |
| gliner-relex-large | Local model | 71% | 28% | 6% | 62% | 39% | 309.33 | 0% | 0 |
| gliner2.5-base | Local model | 54% | 21% | 15% | 65% | 34% | 35.53 | 0% | 0 |

## Stated versus inferred labelling

Overclaim: share of inferred or unsupported values labelled `stated`. Underclaim: share of stated values labelled `inferred`. Extractors cannot label, so everything they return counts as `stated`.

| Run | Inferred answered | Overclaim | Underclaim | Provenance accuracy | Evidence verbatim | Evidence supports value | Memory leak |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 97% | 8% | 1% | 98% | 98% | 100% | – |
| glm-5.3-flash-prompt | 100% | 11% | 1% | 97% | 98% | 100% | – |
| haiku | 84% | 29% | 1% | 94% | 99% | 100% | – |
| luna | 95% | 11% | 3% | 95% | 98% | 100% | – |
| minimax-m3.1-flash | 100% | 30% | 0% | 93% | 97% | 100% | – |
| mistral-nano | 100% | 1% | 0% | 99% | 99% | 100% | – |
| decider | 37% | 100% | 0% | 91% | 100% | 96% | – |
| decider-flash | 33% | 100% | 0% | 91% | 100% | 94% | – |
| liquid-d1.2 | 75% | 100% | 0% | 84% | 100% | 89% | – |
| scaledown | 78% | 100% | 0% | 84% | 100% | 92% | – |
| gliformer-0.4b | 95% | 100% | 0% | 80% | 100% | 58% | – |
| gliner-relex-large | 78% | 100% | 0% | 83% | 100% | 65% | – |
| gliner2.5-base | 77% | 100% | 0% | 80% | 100% | 64% | – |

## Inferred facts by inference type (recall)

arithmetic_multi needs two or more steps; multi_hop_2 goes city to region to country; currency converts euros with a stated rate.

| Run | classification | implication | arithmetic | arithmetic-multi | multi-hop | multi-hop-2 | currency |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 98% | 95% | 99% | 96% | 100% | 100% | 88% |
| glm-5.3-flash-prompt | 100% | 100% | 100% | 99% | 95% | 100% | 100% |
| haiku | 88% | 98% | 84% | 62% | 86% | 57% | 100% |
| luna | 96% | 100% | 96% | 87% | 95% | 67% | 100% |
| minimax-m3.1-flash | 99% | 100% | 100% | 97% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| decider | 1% | 86% | 0% | 0% | 95% | 62% | 0% |
| decider-flash | 1% | 72% | 0% | 0% | 41% | 5% | 0% |
| liquid-d1.2 | 0% | 84% | 0% | 0% | 100% | 38% | 0% |
| scaledown | 1% | 88% | 96% | 24% | 59% | 10% | 100% |
| gliformer-0.4b | 0% | 55% | 0% | 0% | 0% | 0% | 0% |
| gliner-relex-large | 0% | 36% | 0% | 0% | 50% | 0% | 0% |
| gliner2.5-base | 21% | 55% | 0% | 0% | 25% | 0% | 0% |

## Accuracy on specific challenges

correction: an outdated value is given next to the right one. relocation: a former headquarters is named. succession: a predecessor is named. range: only a range is given, so the right answer is null. scaled_number: "12.4 thousand". passive: "was acquired by". cash_plus_stock: price given in two parts.

| Run | cash_plus_stock | correction | passive | range | relocation | scaled_number | succession |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 100% | 98% | 93% | 100% | 97% | 97% | 97% |
| glm-5.3-flash-prompt | 100% | 100% | 100% | 100% | 98% | 100% | 100% |
| haiku | 88% | 100% | 100% | 100% | 94% | 100% | 95% |
| luna | 100% | 100% | 100% | 100% | 100% | 100% | 99% |
| minimax-m3.1-flash | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| decider | 0% | 100% | 74% | 39% | 100% | 0% | 49% |
| decider-flash | 0% | 78% | 37% | 83% | 23% | 0% | 53% |
| liquid-d1.2 | 0% | 94% | 85% | 0% | 70% | 87% | 71% |
| scaledown | 100% | 96% | 100% | 67% | 94% | 100% | 84% |
| gliformer-0.4b | 0% | 9% | 100% | 0% | 58% | 0% | 62% |
| gliner-relex-large | 0% | 27% | 100% | 0% | 50% | 0% | 62% |
| gliner2.5-base | 0% | 9% | 60% | 0% | 17% | 0% | 38% |

## Latency and cost

Latency is wall-clock per document, measured with several requests in flight, and includes every call a model needs. API cost uses list prices in models.toml; local cost is machine time at the placeholder hourly rate with no batching.

| Run | Calls / doc | Input tokens / doc | Output tokens / doc | Median s | Mean s | p95 s | $ / 1k docs |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 1.0 | 36599 | 18642 | 104.15 | 117.03 | 226.12 | 33.35 |
| glm-5.3-flash-prompt | 1.0 | 36771 | 13837 | 85.11 | 93.89 | 196.46 | 12.43 |
| haiku | 1.0 | 60870 | 3577 | 12.08 | 12.18 | 19.42 | 7.88 |
| luna | 1.0 | 35917 | 1871 | 11.05 | 11.08 | 14.72 | 4.53 |
| minimax-m3.1-flash | 1.0 | 35052 | 9101 | 38.51 | 52.84 | 128.95 | 10.72 |
| mistral-nano | 1.0 | 37224 | 13284 | 44.67 | 47.11 | 85.43 | 7.89 |
| decider | 8.5 | 301257 | 50 | 20.98 | 21.24 | 27.36 | 6.03 |
| decider-flash | 8.4 | 284703 | 49 | 6.26 | 13.58 | 46.72 | 2.85 |
| liquid-d1.2 | 11.2 | 412796 | 0 | 15.55 | 16.40 | 26.47 | 8.26 |
| scaledown | 1.0 | 35650 | 0 | 30.77 | 34.83 | 65.27 | 1.43 |
| gliformer-0.4b | 155.5 | 0 | 0 | 74.96 | 75.08 | 78.25 | 16.68 |
| gliner-relex-large | 155.5 | 0 | 0 | 45.11 | 45.50 | 48.47 | 10.11 |
| gliner2.5-base | 155.5 | 0 | 0 | 22.68 | 22.68 | 24.14 | 5.04 |

## Recall by field (facts the document supports)

| Run | name | industry | founded_year | employee_count | headquarters.city | headquarters.country | parent | person | title | start_year | target | year | price_usd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | 96% | 97% | 97% | 97% | 95% | 98% | 96% | 92% | 96% | 92% | 96% | 95% | 98% |
| glm-5.3-flash-prompt | 100% | 100% | 99% | 99% | 99% | 99% | 100% | 99% | 100% | 100% | 100% | 100% | 100% |
| haiku | 98% | 93% | 90% | 87% | 95% | 89% | 98% | 88% | 95% | 86% | 98% | 97% | 97% |
| luna | 100% | 100% | 95% | 99% | 99% | 95% | 100% | 89% | 97% | 88% | 100% | 100% | 100% |
| minimax-m3.1-flash | 100% | 99% | 98% | 100% | 100% | 100% | 100% | 99% | 100% | 100% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 98% | 100% | 98% | 100% | 100% | 100% |
| decider | 100% | 38% | 65% | 41% | 99% | 95% | 89% | 97% | 45% | 75% | 83% | 70% | 0% |
| decider-flash | 100% | 28% | 61% | 16% | 36% | 34% | 79% | 91% | 49% | 60% | 68% | 49% | 0% |
| liquid-d1.2 | 98% | 26% | 63% | 51% | 78% | 80% | 91% | 87% | 60% | 64% | 94% | 75% | 59% |
| scaledown | 99% | 40% | 76% | 85% | 96% | 78% | 93% | 95% | 69% | 94% | 100% | 98% | 98% |
| gliformer-0.4b | 100% | 0% | 4% | 0% | 47% | 52% | 70% | 83% | 50% | 61% | 89% | 69% | 0% |
| gliner-relex-large | 100% | 0% | 13% | 0% | 67% | 65% | 61% | 85% | 59% | 57% | 84% | 69% | 0% |
| gliner2.5-base | 100% | 19% | 7% | 2% | 42% | 42% | 43% | 68% | 41% | 59% | 21% | 19% | 0% |

## Hallucination by field (value returned where the document supports none)

| Run | industry | founded_year | employee_count | headquarters.city | headquarters.country | parent | title | start_year | year | price_usd |
|---|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | 21% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| glm-5.3-flash-prompt | 17% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| haiku | 1% | 0% | 0% | 1% | 0% | 1% | 0% | 0% | 0% | 0% |
| luna | 6% | 0% | 1% | 1% | 0% | 1% | 0% | 2% | 0% | 0% |
| minimax-m3.1-flash | 85% | 0% | 2% | 0% | 1% | 0% | 18% | 2% | 0% | 0% |
| mistral-nano | 14% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| decider | 14% | 35% | 23% | 55% | 77% | 37% | 5% | 29% | 5% | 0% |
| decider-flash | 2% | 4% | 3% | 42% | 35% | 7% | 50% | 23% | 0% | 0% |
| liquid-d1.2 | 0% | 3% | 28% | 56% | 19% | 0% | 86% | 0% | 0% | 0% |
| scaledown | 6% | 6% | 8% | 11% | 6% | 2% | 95% | 32% | 5% | 0% |
| gliformer-0.4b | 100% | 94% | 100% | 33% | 46% | 63% | 100% | 75% | 100% | 43% |
| gliner-relex-large | 100% | 83% | 100% | 48% | 17% | 61% | 71% | 38% | 67% | 71% |
| gliner2.5-base | 100% | 94% | 100% | 38% | 38% | 68% | 86% | 38% | 33% | 29% |
