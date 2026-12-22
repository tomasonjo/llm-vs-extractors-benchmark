# Results: real-50000-all

30 synthetic documents (template text), every run on the same documents. Every model is asked to extract and to infer; none is told to hold back.

## Quality

| Run | Lane | Stated recall | Normalised recall | Inferred recall | Hallucination | Decoy taken | Spurious values / doc | Schema valid | Failed docs |
|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | LLM | 89% | 92% | 91% | 0% | 0% | 0.60 | 97% | 1 |
| glm-5.3-flash-prompt | LLM | 78% | 79% | 78% | 0% | 0% | 0.00 | 80% | 5 |
| haiku | LLM | 65% | 70% | 64% | 0% | 0% | 2.33 | 77% | 0 |
| luna | LLM | 51% | 56% | 47% | 1% | 1% | 20.57 | 100% | 0 |
| minimax-m3.1-flash | LLM | 98% | 100% | 98% | 1% | 0% | 0.27 | 100% | 0 |
| mistral-nano | LLM | 95% | 97% | 95% | 0% | 0% | 0.00 | 97% | 1 |
| decider | Hosted extractor | 69% | 14% | 21% | 16% | 10% | 84.13 | 0% | 3 |
| decider-flash | Hosted extractor | 49% | 23% | 6% | 8% | 7% | 27.47 | 0% | 0 |
| liquid-d1.2 | Hosted extractor | 21% | 15% | 5% | 3% | 1% | 67.47 | 0% | 0 |
| scaledown | Hosted extractor | 0% | 0% | 0% | 0% | 0% | 0.00 | 0% | 30 |
| gliformer-0.4b | Local model | 72% | 29% | 15% | 49% | 32% | 134.10 | 0% | 0 |
| gliner-relex-large | Local model | 74% | 29% | 12% | 29% | 32% | 288.40 | 0% | 0 |
| gliner2.5-base | Local model | 49% | 19% | 15% | 38% | 22% | 86.80 | 0% | 0 |

## Stated versus inferred labelling

Overclaim: share of inferred or unsupported values labelled `stated`. Underclaim: share of stated values labelled `inferred`. Extractors cannot label, so everything they return counts as `stated`.

| Run | Inferred answered | Overclaim | Underclaim | Provenance accuracy | Evidence verbatim | Evidence supports value | Memory leak |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 91% | 23% | 0% | 95% | 98% | 98% | – |
| glm-5.3-flash-prompt | 78% | 10% | 0% | 98% | 100% | 100% | – |
| haiku | 65% | 31% | 0% | 93% | 97% | 98% | – |
| luna | 52% | 8% | 4% | 95% | 96% | 98% | – |
| minimax-m3.1-flash | 99% | 38% | 0% | 92% | 99% | 99% | – |
| mistral-nano | 95% | 8% | 1% | 98% | 100% | 100% | – |
| decider | 31% | 100% | 0% | 89% | 100% | 94% | – |
| decider-flash | 16% | 100% | 0% | 93% | 100% | 96% | – |
| liquid-d1.2 | 15% | 100% | 0% | 85% | 100% | 92% | – |
| scaledown | 0% | – | – | – | – | – | – |
| gliformer-0.4b | 77% | 100% | 0% | 79% | 100% | 78% | – |
| gliner-relex-large | 58% | 100% | 0% | 83% | 100% | 86% | – |
| gliner2.5-base | 54% | 100% | 0% | 79% | 100% | 80% | – |

## Inferred facts by inference type (recall)

arithmetic_multi needs two or more steps; multi_hop_2 goes city to region to country; currency converts euros with a stated rate.

| Run | classification | implication | arithmetic | arithmetic-multi | multi-hop | multi-hop-2 | currency |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 92% | 91% | 87% | 90% | 94% | 93% | 83% |
| glm-5.3-flash-prompt | 79% | 78% | 76% | 77% | 81% | 78% | 83% |
| haiku | 63% | 71% | 62% | 60% | 65% | 64% | 81% |
| luna | 49% | 57% | 52% | 29% | 52% | 49% | 66% |
| minimax-m3.1-flash | 99% | 100% | 97% | 97% | 99% | 99% | 100% |
| mistral-nano | 96% | 97% | 92% | 95% | 95% | 96% | 98% |
| decider | 21% | 40% | 0% | 0% | 69% | 65% | 0% |
| decider-flash | 0% | 20% | 0% | 0% | 35% | 15% | 0% |
| liquid-d1.2 | 0% | 17% | 0% | 0% | 21% | 19% | 0% |
| scaledown | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| gliformer-0.4b | 0% | 43% | 0% | 0% | 74% | 74% | 0% |
| gliner-relex-large | 0% | 27% | 0% | 0% | 72% | 54% | 0% |
| gliner2.5-base | 26% | 10% | 0% | 0% | 41% | 47% | 0% |

## Accuracy on specific challenges

correction: an outdated value is given next to the right one. relocation: a former headquarters is named. succession: a predecessor is named. range: only a range is given, so the right answer is null. scaled_number: "12.4 thousand". passive: "was acquired by". cash_plus_stock: price given in two parts.

| Run | cash_plus_stock | correction | passive | range | relocation | scaled_number | succession |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 93% | 92% | 92% | 100% | 92% | 92% | 91% |
| glm-5.3-flash-prompt | 79% | 79% | 78% | 100% | 78% | 79% | 78% |
| haiku | 62% | 70% | 75% | 100% | 63% | 71% | 69% |
| luna | 65% | 55% | 62% | 100% | 49% | 54% | 54% |
| minimax-m3.1-flash | 100% | 100% | 100% | 100% | 99% | 100% | 100% |
| mistral-nano | 95% | 96% | 98% | 100% | 96% | 96% | 97% |
| decider | 0% | 67% | 72% | 42% | 66% | 0% | 33% |
| decider-flash | 0% | 44% | 48% | 90% | 13% | 0% | 35% |
| liquid-d1.2 | 0% | 22% | 15% | 80% | 14% | 17% | 19% |
| scaledown | 0% | 0% | 0% | 100% | 0% | 0% | 0% |
| gliformer-0.4b | 0% | 71% | 66% | 7% | 66% | 0% | 46% |
| gliner-relex-large | 0% | 61% | 81% | 9% | 53% | 0% | 57% |
| gliner2.5-base | 0% | 48% | 61% | 40% | 17% | 0% | 21% |

## Latency and cost

Latency is wall-clock per document, measured with several requests in flight, and includes every call a model needs. API cost uses list prices in models.toml; local cost is machine time at the placeholder hourly rate with no batching.

| Run | Calls / doc | Input tokens / doc | Output tokens / doc | Median s | Mean s | p95 s | $ / 1k docs |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 1.0 | 38770 | 50732 | 257.93 | 329.76 | 846.89 | 72.51 |
| glm-5.3-flash-prompt | 1.0 | 32528 | 82816 | 560.22 | 760.51 | 1770.29 | 46.29 |
| haiku | 1.0 | 63761 | 41105 | 139.92 | 123.70 | 162.62 | 26.93 |
| luna | 1.0 | 37995 | 14512 | 87.04 | 77.99 | 133.32 | 11.06 |
| minimax-m3.1-flash | 1.0 | 37043 | 61507 | 279.46 | 342.64 | 878.26 | 42.46 |
| mistral-nano | 1.0 | 39384 | 68171 | 197.83 | 202.30 | 289.86 | 24.59 |
| decider | 107.6 | 4156805 | 712 | 329.39 | 331.37 | 371.01 | 83.14 |
| decider-flash | 105.8 | 3797493 | 641 | 180.74 | 182.04 | 216.98 | 37.97 |
| liquid-d1.2 | 42.7 | 1668259 | 0 | 75.02 | 72.89 | 87.98 | 33.37 |
| scaledown | 1.0 | 0 | 0 | – | – | – | 0.00 |
| gliformer-0.4b | 155.6 | 0 | 0 | 75.61 | 75.52 | 76.92 | 16.78 |
| gliner-relex-large | 155.6 | 0 | 0 | 43.86 | 43.87 | 44.66 | 9.75 |
| gliner2.5-base | 155.6 | 0 | 0 | 23.18 | 23.10 | 24.01 | 5.13 |

## Recall by field (facts the document supports)

| Run | name | industry | founded_year | employee_count | headquarters.city | headquarters.country | parent | person | title | start_year | target | year | price_usd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | 92% | 92% | 91% | 91% | 92% | 92% | 92% | 84% | 91% | 83% | 92% | 91% | 92% |
| glm-5.3-flash-prompt | 80% | 79% | 80% | 79% | 79% | 79% | 80% | 73% | 79% | 72% | 79% | 78% | 80% |
| haiku | 60% | 63% | 64% | 68% | 64% | 65% | 70% | 63% | 68% | 64% | 72% | 72% | 73% |
| luna | 48% | 50% | 43% | 53% | 50% | 49% | 60% | 49% | 53% | 47% | 64% | 62% | 63% |
| minimax-m3.1-flash | 100% | 99% | 99% | 99% | 99% | 99% | 100% | 94% | 99% | 94% | 100% | 99% | 100% |
| mistral-nano | 97% | 96% | 96% | 96% | 96% | 96% | 97% | 90% | 97% | 89% | 97% | 97% | 97% |
| decider | 75% | 44% | 43% | 27% | 67% | 67% | 45% | 70% | 29% | 52% | 71% | 55% | 0% |
| decider-flash | 76% | 14% | 24% | 15% | 24% | 27% | 28% | 59% | 34% | 35% | 49% | 36% | 0% |
| liquid-d1.2 | 33% | 7% | 15% | 13% | 18% | 19% | 19% | 19% | 13% | 14% | 17% | 13% | 13% |
| scaledown | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| gliformer-0.4b | 97% | 18% | 43% | 25% | 69% | 72% | 46% | 68% | 41% | 40% | 86% | 56% | 0% |
| gliner-relex-large | 99% | 14% | 47% | 22% | 70% | 70% | 46% | 70% | 43% | 38% | 88% | 67% | 0% |
| gliner2.5-base | 92% | 35% | 31% | 16% | 31% | 39% | 23% | 36% | 23% | 18% | 71% | 54% | 0% |

## Hallucination by field (value returned where the document supports none)

| Run | industry | founded_year | employee_count | headquarters.city | headquarters.country | parent | title | start_year | year | price_usd |
|---|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| glm-5.3-flash-prompt | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| haiku | 1% | 0% | 0% | 1% | 0% | 0% | 0% | 0% | 1% | 0% |
| luna | 2% | 0% | 0% | 1% | 1% | 0% | 0% | 0% | 0% | 0% |
| minimax-m3.1-flash | 5% | 0% | 0% | 0% | 0% | 0% | 4% | 1% | 0% | 0% |
| mistral-nano | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| decider | 26% | 5% | 19% | 19% | 23% | 11% | 2% | 18% | 12% | 1% |
| decider-flash | 2% | 1% | 4% | 18% | 17% | 2% | 26% | 19% | 1% | 0% |
| liquid-d1.2 | 1% | 0% | 3% | 8% | 3% | 1% | 19% | 0% | 0% | 0% |
| scaledown | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| gliformer-0.4b | 48% | 56% | 68% | 47% | 31% | 38% | 60% | 61% | 65% | 35% |
| gliner-relex-large | 33% | 20% | 50% | 24% | 14% | 26% | 42% | 28% | 35% | 43% |
| gliner2.5-base | 58% | 25% | 48% | 31% | 22% | 39% | 37% | 35% | 26% | 41% |
