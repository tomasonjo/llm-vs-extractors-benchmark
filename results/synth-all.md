# Results: synth-all

300 synthetic documents (template text), every run on the same documents. Every model is asked to extract and to infer; none is told to hold back.

## Quality

| Run | Lane | Stated recall | Normalised recall | Inferred recall | Hallucination | Decoy taken | Spurious values / doc | Schema valid | Failed docs |
|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | LLM | 100% | 100% | 100% | 0% | 0% | 0.00 | 100% | 0 |
| deepseek-flash-prompt | LLM | 100% | 100% | 100% | 0% | 0% | 0.01 | 100% | 1 |
| glm-5.3-flash | LLM | 98% | 97% | 97% | 0% | 0% | 0.08 | 100% | 0 |
| glm-5.3-flash-prompt | LLM | 100% | 100% | 100% | 0% | 1% | 0.02 | 100% | 0 |
| haiku | LLM | 99% | 99% | 99% | 1% | 1% | 0.05 | 100% | 0 |
| luna | LLM | 100% | 100% | 100% | 0% | 0% | 0.00 | 100% | 0 |
| minimax-m3.1-flash | LLM | 100% | 100% | 100% | 8% | 22% | 0.16 | 100% | 0 |
| minimax-m3.1-flash-prompt | LLM | 100% | 100% | 99% | 7% | 24% | 0.14 | 100% | 0 |
| mistral-nano | LLM | 100% | 100% | 100% | 0% | 0% | 0.00 | 100% | 0 |
| decider | Hosted extractor | 100% | 26% | 26% | 35% | 26% | 1.83 | 36% | 0 |
| decider-flash | Hosted extractor | 89% | 42% | 16% | 21% | 25% | 0.52 | 21% | 0 |
| liquid-d1.2 | Hosted extractor | 99% | 62% | 24% | 10% | 3% | 5.74 | 13% | 0 |
| scaledown | Hosted extractor | 99% | 79% | 70% | 8% | 21% | 0.04 | 13% | 0 |
| gliformer-0.4b | Local model | 68% | 29% | 10% | 37% | 49% | 2.51 | 10% | 0 |
| gliner-relex-large | Local model | 72% | 29% | 12% | 22% | 34% | 0.66 | 6% | 0 |
| gliner2.5-base | Local model | 52% | 21% | 10% | 28% | 23% | 0.66 | 49% | 0 |
| gliner2.5-base-anchored | Local model | 56% | 22% | 12% | 48% | 24% | 2.93 | 61% | 0 |
| span_only | Baseline | 100% | 100% | 0% | 0% | 0% | 0.00 | 100% | 0 |

## Stated versus inferred labelling

Overclaim: share of inferred or unsupported values labelled `stated`. Underclaim: share of stated values labelled `inferred`. Extractors cannot label, so everything they return counts as `stated`.

| Run | Inferred answered | Overclaim | Underclaim | Provenance accuracy | Evidence verbatim | Evidence supports value | Memory leak |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 100% | 3% | 1% | 99% | 100% | 100% | 0% |
| deepseek-flash-prompt | 100% | 1% | 1% | 99% | 100% | 100% | 0% |
| glm-5.3-flash | 97% | 5% | 0% | 99% | 99% | 100% | 0% |
| glm-5.3-flash-prompt | 100% | 3% | 1% | 99% | 99% | 100% | 0% |
| haiku | 100% | 10% | 0% | 98% | 100% | 100% | 0% |
| luna | 100% | 1% | 1% | 99% | 99% | 100% | 0% |
| minimax-m3.1-flash | 100% | 19% | 0% | 95% | 99% | 100% | 0% |
| minimax-m3.1-flash-prompt | 100% | 17% | 0% | 96% | 99% | 100% | 0% |
| mistral-nano | 100% | 0% | 0% | 100% | 100% | 100% | 0% |
| decider | 46% | 100% | 0% | 88% | 100% | 95% | – |
| decider-flash | 41% | 100% | 0% | 89% | 100% | 96% | – |
| liquid-d1.2 | 71% | 100% | 0% | 83% | 100% | 92% | – |
| scaledown | 92% | 100% | 0% | 79% | 100% | 91% | – |
| gliformer-0.4b | 61% | 100% | 0% | 81% | 100% | 82% | – |
| gliner-relex-large | 55% | 100% | 0% | 83% | 100% | 87% | – |
| gliner2.5-base | 44% | 100% | 0% | 81% | 100% | 85% | – |
| gliner2.5-base-anchored | 50% | 100% | 0% | 81% | 100% | 77% | – |
| span_only | 0% | – | 0% | 100% | 100% | 100% | – |

## Inferred facts by inference type (recall)

arithmetic_multi needs two or more steps; multi_hop_2 goes city to region to country; currency converts euros with a stated rate.

| Run | classification | implication | arithmetic | arithmetic-multi | multi-hop | multi-hop-2 | currency |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 100% | 100% | 100% | – | 100% | – | – |
| deepseek-flash-prompt | 99% | 100% | 100% | – | 100% | – | – |
| glm-5.3-flash | 97% | 97% | 98% | – | 96% | – | – |
| glm-5.3-flash-prompt | 100% | 100% | 100% | – | 100% | – | – |
| haiku | 100% | 100% | 99% | – | 98% | – | – |
| luna | 98% | 100% | 100% | – | 100% | – | – |
| minimax-m3.1-flash | 98% | 100% | 100% | – | 100% | – | – |
| minimax-m3.1-flash-prompt | 98% | 100% | 100% | – | 100% | – | – |
| mistral-nano | 99% | 100% | 100% | – | 100% | – | – |
| decider | 0% | 97% | 0% | – | 99% | – | – |
| decider-flash | 0% | 61% | 0% | – | 60% | – | – |
| liquid-d1.2 | 0% | 88% | 0% | – | 95% | – | – |
| scaledown | 7% | 73% | 99% | – | 93% | – | – |
| gliformer-0.4b | 0% | 39% | 0% | – | 34% | – | – |
| gliner-relex-large | 0% | 54% | 0% | – | 30% | – | – |
| gliner2.5-base | 18% | 21% | 0% | – | 23% | – | – |
| gliner2.5-base-anchored | 27% | 6% | 0% | – | 37% | – | – |
| span_only | 0% | 0% | 0% | – | 0% | – | – |

## Latency and cost

Latency is wall-clock per document, measured with several requests in flight, and includes every call a model needs. API cost uses list prices in models.toml; local cost is machine time at the placeholder hourly rate with no batching.

| Run | Calls / doc | Input tokens / doc | Output tokens / doc | Median s | Mean s | p95 s | $ / 1k docs |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 1.0 | 1945 | 4532 | 24.86 | 30.75 | 75.16 | 6.02 |
| deepseek-flash-prompt | 1.0 | 1938 | 6425 | 40.38 | 43.30 | 87.42 | 8.29 |
| glm-5.3-flash | 1.0 | 628 | 5314 | 31.32 | 36.61 | 79.60 | 2.75 |
| glm-5.3-flash-prompt | 1.0 | 1983 | 3924 | 22.45 | 26.66 | 61.53 | 2.26 |
| haiku | 1.0 | 2772 | 1882 | 6.69 | 6.48 | 9.93 | 1.22 |
| luna | 1.0 | 1349 | 1045 | 6.22 | 6.27 | 9.18 | 0.66 |
| minimax-m3.1-flash | 1.0 | 788 | 1859 | 10.40 | 11.36 | 20.65 | 1.23 |
| minimax-m3.1-flash-prompt | 1.0 | 2094 | 1829 | 9.87 | 10.56 | 17.85 | 1.41 |
| mistral-nano | 1.0 | 1971 | 3136 | 9.05 | 10.18 | 20.93 | 1.15 |
| decider | 5.2 | 2399 | 28 | 1.05 | 1.11 | 1.78 | 0.05 |
| decider-flash | 4.8 | 2223 | 26 | 0.77 | 0.76 | 1.14 | 0.02 |
| liquid-d1.2 | 5.6 | 5712 | 0 | 1.34 | 1.42 | 2.55 | 0.11 |
| scaledown | 1.0 | 610 | 0 | 16.45 | 17.62 | 34.44 | 0.02 |
| gliformer-0.4b | 1.0 | 0 | 0 | 0.50 | 0.50 | 0.70 | 0.11 |
| gliner-relex-large | 1.0 | 0 | 0 | 0.25 | 0.26 | 0.34 | 0.06 |
| gliner2.5-base | 1.0 | 0 | 0 | 0.15 | 0.15 | 0.19 | 0.03 |
| gliner2.5-base-anchored | 1.0 | 0 | 0 | 0.15 | 0.16 | 0.21 | 0.04 |
| span_only | 1.0 | 0 | 0 | 0.00 | 0.00 | 0.00 | – |

## Recall by field (facts the document supports)

| Run | name | industry | founded_year | employee_count | headquarters.city | headquarters.country | parent | person | title | start_year | target | year | price_usd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| deepseek-flash-prompt | 100% | 99% | 99% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| glm-5.3-flash | 98% | 97% | 98% | 97% | 96% | 98% | 98% | 98% | 98% | 98% | 96% | 97% | 96% |
| glm-5.3-flash-prompt | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| haiku | 100% | 100% | 100% | 98% | 97% | 97% | 100% | 99% | 100% | 99% | 100% | 100% | 100% |
| luna | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 98% | 99% | 99% | 100% | 100% | 100% |
| minimax-m3.1-flash | 100% | 100% | 100% | 100% | 99% | 99% | 100% | 100% | 99% | 100% | 100% | 100% | 100% |
| minimax-m3.1-flash-prompt | 100% | 100% | 100% | 100% | 99% | 100% | 100% | 100% | 99% | 100% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| decider | 100% | 38% | 61% | 45% | 100% | 99% | 98% | 100% | 48% | 68% | 100% | 65% | 0% |
| decider-flash | 100% | 39% | 61% | 34% | 53% | 70% | 69% | 98% | 67% | 67% | 93% | 59% | 0% |
| liquid-d1.2 | 99% | 39% | 61% | 45% | 98% | 98% | 92% | 100% | 68% | 67% | 98% | 64% | 63% |
| scaledown | 99% | 44% | 99% | 99% | 99% | 96% | 83% | 100% | 68% | 100% | 100% | 100% | 100% |
| gliformer-0.4b | 95% | 22% | 35% | 26% | 48% | 43% | 44% | 76% | 50% | 45% | 73% | 37% | 0% |
| gliner-relex-large | 100% | 14% | 47% | 27% | 61% | 55% | 65% | 75% | 50% | 28% | 81% | 50% | 0% |
| gliner2.5-base | 94% | 33% | 26% | 19% | 31% | 31% | 30% | 41% | 25% | 24% | 78% | 45% | 0% |
| gliner2.5-base-anchored | 97% | 39% | 46% | 27% | 47% | 51% | 23% | 37% | 22% | 19% | 58% | 30% | 0% |
| span_only | 100% | 55% | 61% | 72% | 100% | 72% | 37% | 100% | 79% | 68% | 100% | 65% | 65% |

## Hallucination by field (value returned where the document supports none)

| Run | industry | founded_year | employee_count | headquarters.city | headquarters.country | parent | title | start_year | year | price_usd |
|---|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | 2% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| deepseek-flash-prompt | 3% | 0% | 0% | 0% | 0% | 0% | 0% | 1% | 0% | 0% |
| glm-5.3-flash | 2% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| glm-5.3-flash-prompt | 2% | 0% | 0% | 0% | 0% | 0% | 0% | 1% | 0% | 0% |
| haiku | 1% | 0% | 0% | 1% | 0% | 0% | 0% | 3% | 0% | 0% |
| luna | 2% | 0% | 0% | 0% | 0% | 0% | 0% | 1% | 0% | 0% |
| minimax-m3.1-flash | 32% | 3% | 1% | 1% | 0% | 0% | 18% | 39% | 0% | 0% |
| minimax-m3.1-flash-prompt | 20% | 6% | 0% | 0% | 0% | 0% | 10% | 43% | 0% | 0% |
| mistral-nano | 3% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| decider | 26% | 40% | 33% | 67% | 83% | 3% | 11% | 23% | 6% | 2% |
| decider-flash | 4% | 12% | 8% | 38% | 38% | 10% | 84% | 42% | 4% | 0% |
| liquid-d1.2 | 1% | 0% | 3% | 38% | 16% | 0% | 81% | 4% | 0% | 0% |
| scaledown | 0% | 8% | 1% | 4% | 0% | 0% | 100% | 40% | 2% | 0% |
| gliformer-0.4b | 32% | 43% | 38% | 48% | 38% | 8% | 79% | 64% | 68% | 31% |
| gliner-relex-large | 17% | 17% | 13% | 30% | 16% | 12% | 71% | 21% | 68% | 59% |
| gliner2.5-base | 40% | 25% | 25% | 26% | 19% | 27% | 53% | 29% | 28% | 31% |
| gliner2.5-base-anchored | 59% | 66% | 63% | 60% | 53% | 33% | 31% | 21% | 21% | 26% |
| span_only | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
