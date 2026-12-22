# Results: real50k-1art-all

30 synthetic documents (template text), every run on the same documents. Every model is asked to extract and to infer; none is told to hold back.

## Quality

| Run | Lane | Stated recall | Normalised recall | Inferred recall | Hallucination | Decoy taken | Spurious values / doc | Schema valid | Failed docs |
|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | LLM | 99% | 100% | 100% | 2% | 0% | 0.00 | 100% | 0 |
| glm-5.3-flash-prompt | LLM | 100% | 100% | 100% | 2% | 0% | 0.00 | 100% | 0 |
| haiku | LLM | 98% | 100% | 92% | 0% | 0% | 0.07 | 100% | 0 |
| luna | LLM | 97% | 100% | 92% | 1% | 0% | 0.00 | 100% | 0 |
| minimax-m3.1-flash | LLM | 99% | 100% | 97% | 8% | 1% | 0.03 | 100% | 0 |
| mistral-nano | LLM | 99% | 100% | 99% | 1% | 0% | 0.00 | 100% | 0 |
| decider | Hosted extractor | 99% | 29% | 22% | 29% | 22% | 6.63 | 7% | 0 |
| decider-flash | Hosted extractor | 79% | 46% | 10% | 14% | 19% | 3.33 | 10% | 0 |
| liquid-d1.2 | Hosted extractor | 92% | 67% | 20% | 13% | 4% | 17.23 | 3% | 0 |
| scaledown | Hosted extractor | 99% | 86% | 54% | 9% | 7% | 0.20 | 10% | 0 |
| gliformer-0.4b | Local model | 65% | 27% | 15% | 70% | 39% | 23.80 | 0% | 0 |
| gliner-relex-large | Local model | 72% | 20% | 6% | 58% | 30% | 323.20 | 0% | 0 |
| gliner2.5-base | Local model | 41% | 5% | 12% | 61% | 29% | 29.80 | 10% | 0 |

## Stated versus inferred labelling

Overclaim: share of inferred or unsupported values labelled `stated`. Underclaim: share of stated values labelled `inferred`. Extractors cannot label, so everything they return counts as `stated`.

| Run | Inferred answered | Overclaim | Underclaim | Provenance accuracy | Evidence verbatim | Evidence supports value | Memory leak |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 100% | 9% | 0% | 98% | 100% | 100% | – |
| glm-5.3-flash-prompt | 100% | 10% | 0% | 98% | 100% | 100% | – |
| haiku | 96% | 18% | 0% | 96% | 99% | 100% | – |
| luna | 93% | 11% | 2% | 96% | 99% | 100% | – |
| minimax-m3.1-flash | 99% | 31% | 0% | 93% | 99% | 100% | – |
| mistral-nano | 99% | 6% | 1% | 98% | 100% | 100% | – |
| decider | 43% | 100% | 0% | 90% | 100% | 97% | – |
| decider-flash | 28% | 100% | 0% | 93% | 100% | 97% | – |
| liquid-d1.2 | 75% | 100% | 0% | 84% | 100% | 91% | – |
| scaledown | 93% | 100% | 0% | 82% | 100% | 93% | – |
| gliformer-0.4b | 94% | 100% | 0% | 80% | 100% | 62% | – |
| gliner-relex-large | 69% | 100% | 0% | 84% | 100% | 70% | – |
| gliner2.5-base | 71% | 100% | 0% | 79% | 100% | 59% | – |

## Inferred facts by inference type (recall)

arithmetic_multi needs two or more steps; multi_hop_2 goes city to region to country; currency converts euros with a stated rate.

| Run | classification | implication | arithmetic | arithmetic-multi | multi-hop | multi-hop-2 | currency |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 100% | 100% | 98% | 100% | 100% | 100% | 100% |
| glm-5.3-flash-prompt | 100% | 100% | 98% | 100% | 100% | 100% | 100% |
| haiku | 98% | 100% | 87% | 80% | 100% | 100% | 100% |
| luna | 91% | 100% | 96% | 78% | 92% | 100% | 100% |
| minimax-m3.1-flash | 100% | 100% | 93% | 93% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 96% | 100% | 100% | 100% | 100% |
| decider | 2% | 87% | 0% | 0% | 100% | 92% | 0% |
| decider-flash | 0% | 39% | 0% | 0% | 69% | 25% | 0% |
| liquid-d1.2 | 0% | 83% | 0% | 0% | 92% | 92% | 0% |
| scaledown | 9% | 78% | 95% | 27% | 100% | 75% | 100% |
| gliformer-0.4b | 0% | 62% | 0% | 0% | 100% | 0% | 0% |
| gliner-relex-large | 0% | 12% | 0% | 0% | 60% | 0% | 0% |
| gliner2.5-base | 18% | 25% | 0% | 0% | 60% | 0% | 0% |

## Accuracy on specific challenges

correction: an outdated value is given next to the right one. relocation: a former headquarters is named. succession: a predecessor is named. range: only a range is given, so the right answer is null. scaled_number: "12.4 thousand". passive: "was acquired by". cash_plus_stock: price given in two parts.

| Run | cash_plus_stock | correction | passive | range | relocation | scaled_number | succession |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| glm-5.3-flash-prompt | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| haiku | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| luna | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| minimax-m3.1-flash | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| decider | 0% | 100% | 100% | 11% | 100% | 0% | 55% |
| decider-flash | 0% | 91% | 83% | 44% | 29% | 0% | 73% |
| liquid-d1.2 | 0% | 100% | 92% | 0% | 82% | 73% | 77% |
| scaledown | 100% | 100% | 100% | 56% | 97% | 100% | 91% |
| gliformer-0.4b | 0% | 14% | 100% | 0% | 58% | 0% | 60% |
| gliner-relex-large | 0% | 29% | 67% | 0% | 58% | 0% | 30% |
| gliner2.5-base | 0% | 14% | 33% | 0% | 8% | 0% | 0% |

## Latency and cost

Latency is wall-clock per document, measured with several requests in flight, and includes every call a model needs. API cost uses list prices in models.toml; local cost is machine time at the placeholder hourly rate with no batching.

| Run | Calls / doc | Input tokens / doc | Output tokens / doc | Median s | Mean s | p95 s | $ / 1k docs |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 1.0 | 36520 | 14505 | 94.16 | 102.95 | 180.46 | 28.36 |
| glm-5.3-flash-prompt | 1.0 | 36679 | 11024 | 72.35 | 77.43 | 126.32 | 11.01 |
| haiku | 1.0 | 60769 | 3765 | 12.47 | 12.90 | 18.10 | 7.96 |
| luna | 1.0 | 35828 | 2058 | 11.55 | 12.37 | 18.32 | 4.61 |
| minimax-m3.1-flash | 1.0 | 34964 | 6857 | 33.71 | 39.17 | 64.23 | 9.36 |
| mistral-nano | 1.0 | 37160 | 10042 | 29.45 | 33.56 | 62.10 | 6.91 |
| decider | 8.9 | 316491 | 54 | 22.99 | 23.50 | 32.89 | 6.33 |
| decider-flash | 8.2 | 283459 | 50 | 6.79 | 12.92 | 38.61 | 2.83 |
| liquid-d1.2 | 10.2 | 375111 | 0 | 15.18 | 15.36 | 23.94 | 7.50 |
| scaledown | 1.0 | 35562 | 0 | 22.62 | 23.40 | 38.36 | 1.42 |
| gliformer-0.4b | 155.2 | 0 | 0 | 74.35 | 74.25 | 76.62 | 16.50 |
| gliner-relex-large | 155.2 | 0 | 0 | 44.46 | 44.51 | 45.89 | 9.89 |
| gliner2.5-base | 155.2 | 0 | 0 | 23.03 | 23.23 | 24.38 | 5.16 |

## Recall by field (facts the document supports)

| Run | name | industry | founded_year | employee_count | headquarters.city | headquarters.country | parent | person | title | start_year | target | year | price_usd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 95% | 100% | 97% | 100% | 100% | 100% |
| glm-5.3-flash-prompt | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 98% | 100% | 99% | 100% | 100% | 100% |
| haiku | 100% | 100% | 91% | 99% | 100% | 99% | 100% | 91% | 99% | 92% | 100% | 96% | 100% |
| luna | 100% | 100% | 94% | 100% | 99% | 99% | 100% | 88% | 96% | 87% | 100% | 100% | 100% |
| minimax-m3.1-flash | 100% | 100% | 94% | 99% | 100% | 100% | 100% | 97% | 100% | 99% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 95% | 100% | 97% | 100% | 100% | 100% |
| decider | 100% | 53% | 58% | 49% | 100% | 99% | 83% | 100% | 44% | 74% | 95% | 70% | 0% |
| decider-flash | 100% | 36% | 52% | 36% | 33% | 45% | 52% | 99% | 57% | 64% | 97% | 63% | 0% |
| liquid-d1.2 | 98% | 51% | 57% | 61% | 83% | 90% | 88% | 93% | 60% | 67% | 92% | 67% | 52% |
| scaledown | 100% | 61% | 82% | 91% | 99% | 94% | 90% | 98% | 69% | 95% | 100% | 93% | 97% |
| gliformer-0.4b | 100% | 6% | 16% | 0% | 67% | 71% | 47% | 78% | 47% | 35% | 85% | 78% | 0% |
| gliner-relex-large | 100% | 13% | 29% | 5% | 70% | 74% | 40% | 78% | 39% | 39% | 92% | 67% | 0% |
| gliner2.5-base | 100% | 3% | 13% | 5% | 27% | 23% | 33% | 34% | 21% | 23% | 54% | 44% | 0% |

## Hallucination by field (value returned where the document supports none)

| Run | industry | founded_year | employee_count | headquarters.city | headquarters.country | parent | title | start_year | year | price_usd |
|---|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | 21% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| glm-5.3-flash-prompt | 18% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| haiku | 0% | 0% | 0% | 2% | 0% | 0% | 0% | 0% | 0% | 0% |
| luna | 8% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| minimax-m3.1-flash | 61% | 0% | 2% | 2% | 2% | 0% | 20% | 0% | 9% | 0% |
| mistral-nano | 8% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| decider | 18% | 30% | 25% | 41% | 58% | 21% | 10% | 31% | 27% | 0% |
| decider-flash | 5% | 0% | 9% | 39% | 35% | 4% | 20% | 22% | 0% | 0% |
| liquid-d1.2 | 0% | 0% | 16% | 48% | 14% | 1% | 60% | 12% | 0% | 0% |
| scaledown | 0% | 3% | 11% | 7% | 7% | 1% | 90% | 25% | 9% | 0% |
| gliformer-0.4b | 100% | 100% | 100% | 82% | 50% | 31% | 67% | 80% | 50% | 0% |
| gliner-relex-large | 100% | 80% | 95% | 64% | 30% | 35% | 0% | 10% | 100% | 0% |
| gliner2.5-base | 100% | 90% | 100% | 36% | 30% | 42% | 67% | 30% | 25% | 100% |
