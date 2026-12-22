# Results: long-2500-all

60 synthetic documents (template text), every run on the same documents. Every model is asked to extract and to infer; none is told to hold back.

## Quality

| Run | Lane | Stated recall | Normalised recall | Inferred recall | Hallucination | Decoy taken | Spurious values / doc | Schema valid | Failed docs |
|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | LLM | 96% | 98% | 95% | 2% | 0% | 0.00 | 97% | 2 |
| glm-5.3-flash-prompt | LLM | 99% | 100% | 100% | 2% | 0% | 0.02 | 100% | 0 |
| haiku | LLM | 97% | 99% | 97% | 1% | 0% | 0.07 | 100% | 0 |
| luna | LLM | 97% | 100% | 95% | 1% | 1% | 0.03 | 100% | 0 |
| minimax-m3.1-flash | LLM | 100% | 100% | 100% | 7% | 1% | 0.05 | 100% | 0 |
| mistral-nano | LLM | 99% | 100% | 100% | 1% | 0% | 0.00 | 100% | 0 |
| decider | Hosted extractor | 99% | 27% | 22% | 30% | 11% | 1.55 | 13% | 0 |
| decider-flash | Hosted extractor | 82% | 39% | 15% | 22% | 13% | 2.72 | 3% | 0 |
| liquid-d1.2 | Hosted extractor | 97% | 73% | 21% | 16% | 3% | 16.93 | 2% | 0 |
| scaledown | Hosted extractor | 77% | 59% | 19% | 15% | 17% | 1.17 | 20% | 0 |
| gliformer-0.4b | Local model | 68% | 27% | 10% | 66% | 33% | 7.82 | 0% | 0 |
| gliner-relex-large | Local model | 77% | 32% | 8% | 46% | 42% | 13.90 | 0% | 0 |
| gliner2.5-base | Local model | 62% | 26% | 16% | 51% | 29% | 5.10 | 3% | 0 |

## Stated versus inferred labelling

Overclaim: share of inferred or unsupported values labelled `stated`. Underclaim: share of stated values labelled `inferred`. Extractors cannot label, so everything they return counts as `stated`.

| Run | Inferred answered | Overclaim | Underclaim | Provenance accuracy | Evidence verbatim | Evidence supports value | Memory leak |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 95% | 5% | 1% | 98% | 98% | 100% | – |
| glm-5.3-flash-prompt | 100% | 8% | 1% | 97% | 98% | 100% | – |
| haiku | 97% | 22% | 0% | 96% | 99% | 100% | – |
| luna | 96% | 7% | 4% | 96% | 98% | 100% | – |
| minimax-m3.1-flash | 100% | 26% | 0% | 94% | 98% | 100% | – |
| mistral-nano | 100% | 0% | 0% | 100% | 98% | 100% | – |
| decider | 34% | 100% | 0% | 92% | 100% | 96% | – |
| decider-flash | 39% | 100% | 0% | 90% | 100% | 95% | – |
| liquid-d1.2 | 70% | 100% | 0% | 85% | 100% | 92% | – |
| scaledown | 52% | 100% | 0% | 86% | 100% | 91% | – |
| gliformer-0.4b | 85% | 100% | 0% | 80% | 100% | 66% | – |
| gliner-relex-large | 68% | 100% | 0% | 84% | 100% | 80% | – |
| gliner2.5-base | 71% | 100% | 0% | 82% | 100% | 74% | – |

## Inferred facts by inference type (recall)

arithmetic_multi needs two or more steps; multi_hop_2 goes city to region to country; currency converts euros with a stated rate.

| Run | classification | implication | arithmetic | arithmetic-multi | multi-hop | multi-hop-2 | currency |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 94% | 98% | 96% | 93% | 95% | 100% | 100% |
| glm-5.3-flash-prompt | 100% | 100% | 100% | 99% | 100% | 100% | 100% |
| haiku | 99% | 100% | 95% | 98% | 86% | 95% | 100% |
| luna | 96% | 100% | 99% | 86% | 100% | 90% | 100% |
| minimax-m3.1-flash | 99% | 100% | 100% | 99% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| decider | 2% | 88% | 0% | 0% | 100% | 62% | 0% |
| decider-flash | 0% | 83% | 0% | 0% | 59% | 14% | 0% |
| liquid-d1.2 | 0% | 98% | 0% | 0% | 95% | 38% | 0% |
| scaledown | 4% | 28% | 47% | 7% | 32% | 14% | 75% |
| gliformer-0.4b | 0% | 60% | 0% | 0% | 23% | 10% | 0% |
| gliner-relex-large | 0% | 40% | 0% | 0% | 23% | 29% | 0% |
| gliner2.5-base | 23% | 34% | 0% | 0% | 27% | 38% | 0% |

## Accuracy on specific challenges

correction: an outdated value is given next to the right one. relocation: a former headquarters is named. succession: a predecessor is named. range: only a range is given, so the right answer is null. scaled_number: "12.4 thousand". passive: "was acquired by". cash_plus_stock: price given in two parts.

| Run | cash_plus_stock | correction | passive | range | relocation | scaled_number | succession |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 100% | 98% | 100% | 100% | 97% | 97% | 96% |
| glm-5.3-flash-prompt | 100% | 100% | 100% | 100% | 98% | 100% | 100% |
| haiku | 100% | 100% | 100% | 100% | 94% | 100% | 100% |
| luna | 100% | 100% | 100% | 100% | 98% | 100% | 100% |
| minimax-m3.1-flash | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| decider | 0% | 100% | 96% | 33% | 100% | 0% | 64% |
| decider-flash | 0% | 92% | 63% | 44% | 41% | 0% | 70% |
| liquid-d1.2 | 0% | 100% | 96% | 0% | 97% | 97% | 84% |
| scaledown | 62% | 69% | 89% | 78% | 67% | 77% | 58% |
| gliformer-0.4b | 0% | 37% | 67% | 0% | 48% | 0% | 47% |
| gliner-relex-large | 0% | 47% | 78% | 0% | 52% | 0% | 71% |
| gliner2.5-base | 0% | 37% | 78% | 6% | 8% | 0% | 41% |

## Latency and cost

Latency is wall-clock per document, measured with several requests in flight, and includes every call a model needs. API cost uses list prices in models.toml; local cost is machine time at the placeholder hourly rate with no batching.

| Run | Calls / doc | Input tokens / doc | Output tokens / doc | Median s | Mean s | p95 s | $ / 1k docs |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 1.0 | 3787 | 17022 | 99.15 | 106.58 | 167.95 | 21.56 |
| glm-5.3-flash-prompt | 1.0 | 3838 | 11455 | 70.32 | 76.52 | 136.15 | 6.30 |
| haiku | 1.0 | 5810 | 3514 | 11.83 | 11.73 | 15.11 | 2.34 |
| luna | 1.0 | 3187 | 1846 | 9.19 | 9.35 | 12.09 | 1.24 |
| minimax-m3.1-flash | 1.0 | 2608 | 6150 | 27.38 | 34.75 | 97.84 | 4.08 |
| mistral-nano | 1.0 | 3834 | 10364 | 30.23 | 32.54 | 48.34 | 3.51 |
| decider | 8.2 | 18792 | 49 | 3.15 | 3.11 | 4.04 | 0.38 |
| decider-flash | 8.2 | 18684 | 49 | 1.84 | 1.86 | 2.46 | 0.19 |
| liquid-d1.2 | 10.8 | 31912 | 0 | 3.10 | 3.28 | 5.01 | 0.64 |
| scaledown | 1.0 | 2428 | 0 | 32.57 | 34.32 | 67.12 | 0.10 |
| gliformer-0.4b | 8.8 | 0 | 0 | 4.08 | 4.09 | 4.37 | 0.91 |
| gliner-relex-large | 8.8 | 0 | 0 | 2.42 | 2.42 | 2.60 | 0.54 |
| gliner2.5-base | 8.8 | 0 | 0 | 1.27 | 1.27 | 1.38 | 0.28 |

## Recall by field (facts the document supports)

| Run | name | industry | founded_year | employee_count | headquarters.city | headquarters.country | parent | person | title | start_year | target | year | price_usd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | 97% | 97% | 96% | 96% | 95% | 95% | 97% | 94% | 96% | 94% | 96% | 98% | 97% |
| glm-5.3-flash-prompt | 100% | 100% | 99% | 100% | 99% | 100% | 100% | 97% | 100% | 98% | 100% | 100% | 100% |
| haiku | 100% | 99% | 98% | 97% | 95% | 95% | 100% | 93% | 100% | 93% | 99% | 98% | 98% |
| luna | 100% | 100% | 94% | 99% | 99% | 98% | 100% | 91% | 98% | 91% | 100% | 100% | 100% |
| minimax-m3.1-flash | 100% | 100% | 99% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 98% | 100% | 98% | 100% | 100% | 100% |
| decider | 100% | 36% | 65% | 41% | 99% | 95% | 88% | 100% | 53% | 77% | 95% | 79% | 0% |
| decider-flash | 100% | 36% | 64% | 22% | 45% | 46% | 86% | 91% | 62% | 71% | 78% | 66% | 0% |
| liquid-d1.2 | 100% | 39% | 65% | 60% | 97% | 90% | 99% | 95% | 68% | 71% | 96% | 79% | 60% |
| scaledown | 95% | 33% | 52% | 59% | 63% | 44% | 41% | 76% | 54% | 70% | 84% | 77% | 72% |
| gliformer-0.4b | 100% | 17% | 21% | 15% | 46% | 46% | 67% | 74% | 46% | 56% | 80% | 57% | 0% |
| gliner-relex-large | 100% | 12% | 43% | 20% | 63% | 60% | 55% | 81% | 56% | 54% | 93% | 67% | 0% |
| gliner2.5-base | 98% | 32% | 31% | 9% | 28% | 48% | 37% | 65% | 47% | 48% | 88% | 66% | 0% |

## Hallucination by field (value returned where the document supports none)

| Run | industry | founded_year | employee_count | headquarters.city | headquarters.country | parent | title | start_year | year | price_usd |
|---|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | 17% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| glm-5.3-flash-prompt | 17% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| haiku | 0% | 1% | 2% | 2% | 1% | 0% | 0% | 0% | 0% | 0% |
| luna | 5% | 1% | 0% | 0% | 0% | 0% | 0% | 3% | 0% | 0% |
| minimax-m3.1-flash | 55% | 0% | 3% | 0% | 1% | 0% | 9% | 3% | 0% | 0% |
| mistral-nano | 8% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| decider | 23% | 25% | 34% | 52% | 62% | 14% | 5% | 29% | 0% | 0% |
| decider-flash | 6% | 4% | 14% | 40% | 39% | 14% | 86% | 39% | 0% | 0% |
| liquid-d1.2 | 0% | 3% | 29% | 52% | 19% | 0% | 95% | 5% | 0% | 0% |
| scaledown | 13% | 9% | 16% | 33% | 10% | 1% | 73% | 30% | 5% | 0% |
| gliformer-0.4b | 77% | 83% | 78% | 66% | 47% | 58% | 68% | 64% | 71% | 29% |
| gliner-relex-large | 37% | 43% | 66% | 47% | 19% | 48% | 77% | 27% | 81% | 67% |
| gliner2.5-base | 78% | 38% | 58% | 42% | 22% | 62% | 77% | 44% | 24% | 54% |
