# Results: real50k-4art-all

30 synthetic documents (template text), every run on the same documents. Every model is asked to extract and to infer; none is told to hold back.

## Quality

| Run | Lane | Stated recall | Normalised recall | Inferred recall | Hallucination | Decoy taken | Spurious values / doc | Schema valid | Failed docs |
|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | LLM | 94% | 97% | 96% | 1% | 0% | 0.00 | 97% | 1 |
| glm-5.3-flash-prompt | LLM | 99% | 100% | 100% | 0% | 0% | 0.00 | 100% | 0 |
| haiku | LLM | 93% | 96% | 91% | 0% | 0% | 0.43 | 97% | 0 |
| luna | LLM | 96% | 98% | 88% | 2% | 2% | 1.07 | 100% | 0 |
| minimax-m3.1-flash | LLM | 99% | 100% | 98% | 6% | 1% | 0.30 | 100% | 0 |
| mistral-nano | LLM | 98% | 100% | 99% | 0% | 0% | 0.00 | 100% | 0 |
| decider | Hosted extractor | 99% | 23% | 26% | 26% | 16% | 30.50 | 0% | 0 |
| decider-flash | Hosted extractor | 76% | 36% | 9% | 12% | 12% | 10.80 | 0% | 0 |
| liquid-d1.2 | Hosted extractor | 82% | 60% | 18% | 9% | 5% | 47.53 | 0% | 0 |
| scaledown | Hosted extractor | 79% | 67% | 39% | 8% | 9% | 1.07 | 0% | 5 |
| gliformer-0.4b | Local model | 69% | 28% | 14% | 62% | 26% | 32.40 | 0% | 0 |
| gliner-relex-large | Local model | 74% | 27% | 10% | 41% | 32% | 314.90 | 0% | 0 |
| gliner2.5-base | Local model | 45% | 16% | 11% | 47% | 19% | 47.80 | 0% | 0 |

## Stated versus inferred labelling

Overclaim: share of inferred or unsupported values labelled `stated`. Underclaim: share of stated values labelled `inferred`. Extractors cannot label, so everything they return counts as `stated`.

| Run | Inferred answered | Overclaim | Underclaim | Provenance accuracy | Evidence verbatim | Evidence supports value | Memory leak |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 96% | 12% | 1% | 97% | 100% | 99% | – |
| glm-5.3-flash-prompt | 100% | 12% | 1% | 97% | 100% | 100% | – |
| haiku | 92% | 29% | 0% | 93% | 98% | 99% | – |
| luna | 96% | 11% | 3% | 96% | 97% | 99% | – |
| minimax-m3.1-flash | 99% | 37% | 0% | 91% | 99% | 100% | – |
| mistral-nano | 99% | 7% | 1% | 98% | 100% | 100% | – |
| decider | 40% | 100% | 0% | 90% | 100% | 96% | – |
| decider-flash | 24% | 100% | 0% | 93% | 100% | 97% | – |
| liquid-d1.2 | 63% | 100% | 0% | 83% | 100% | 91% | – |
| scaledown | 71% | 100% | 0% | 81% | 100% | 88% | – |
| gliformer-0.4b | 81% | 100% | 0% | 80% | 100% | 69% | – |
| gliner-relex-large | 60% | 100% | 0% | 84% | 100% | 79% | – |
| gliner2.5-base | 59% | 100% | 0% | 79% | 100% | 70% | – |

## Inferred facts by inference type (recall)

arithmetic_multi needs two or more steps; multi_hop_2 goes city to region to country; currency converts euros with a stated rate.

| Run | classification | implication | arithmetic | arithmetic-multi | multi-hop | multi-hop-2 | currency |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 96% | 97% | 94% | 95% | 97% | 94% | 100% |
| glm-5.3-flash-prompt | 100% | 100% | 99% | 99% | 100% | 100% | 100% |
| haiku | 92% | 95% | 88% | 83% | 95% | 98% | 100% |
| luna | 95% | 99% | 96% | 59% | 98% | 98% | 100% |
| minimax-m3.1-flash | 99% | 100% | 98% | 96% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 99% | 96% | 100% | 100% | 100% |
| decider | 11% | 86% | 0% | 0% | 98% | 100% | 0% |
| decider-flash | 0% | 25% | 0% | 0% | 62% | 27% | 0% |
| liquid-d1.2 | 0% | 65% | 0% | 0% | 78% | 77% | 0% |
| scaledown | 3% | 74% | 80% | 16% | 78% | 73% | 82% |
| gliformer-0.4b | 0% | 61% | 0% | 0% | 44% | 61% | 0% |
| gliner-relex-large | 0% | 29% | 0% | 0% | 67% | 39% | 0% |
| gliner2.5-base | 18% | 16% | 0% | 0% | 28% | 28% | 0% |

## Accuracy on specific challenges

correction: an outdated value is given next to the right one. relocation: a former headquarters is named. succession: a predecessor is named. range: only a range is given, so the right answer is null. scaled_number: "12.4 thousand". passive: "was acquired by". cash_plus_stock: price given in two parts.

| Run | cash_plus_stock | correction | passive | range | relocation | scaled_number | succession |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 100% | 98% | 100% | 100% | 96% | 98% | 95% |
| glm-5.3-flash-prompt | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| haiku | 94% | 98% | 98% | 100% | 97% | 94% | 93% |
| luna | 100% | 100% | 98% | 100% | 99% | 96% | 99% |
| minimax-m3.1-flash | 100% | 100% | 100% | 100% | 100% | 100% | 99% |
| mistral-nano | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| decider | 0% | 100% | 100% | 36% | 100% | 0% | 51% |
| decider-flash | 0% | 73% | 83% | 50% | 17% | 0% | 59% |
| liquid-d1.2 | 0% | 83% | 81% | 32% | 62% | 87% | 66% |
| scaledown | 88% | 79% | 88% | 45% | 80% | 83% | 70% |
| gliformer-0.4b | 0% | 56% | 92% | 17% | 53% | 0% | 57% |
| gliner-relex-large | 0% | 49% | 77% | 17% | 58% | 0% | 69% |
| gliner2.5-base | 0% | 40% | 23% | 17% | 14% | 0% | 34% |

## Latency and cost

Latency is wall-clock per document, measured with several requests in flight, and includes every call a model needs. API cost uses list prices in models.toml; local cost is machine time at the placeholder hourly rate with no batching.

| Run | Calls / doc | Input tokens / doc | Output tokens / doc | Median s | Mean s | p95 s | $ / 1k docs |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 1.0 | 36858 | 34805 | 172.67 | 197.76 | 524.32 | 52.82 |
| glm-5.3-flash-prompt | 1.0 | 37039 | 37855 | 221.92 | 237.78 | 353.02 | 24.48 |
| haiku | 1.0 | 61265 | 12832 | 41.81 | 40.93 | 50.24 | 12.54 |
| luna | 1.0 | 36161 | 6183 | 33.74 | 33.15 | 38.81 | 6.71 |
| minimax-m3.1-flash | 1.0 | 35274 | 22196 | 117.29 | 121.58 | 151.71 | 18.61 |
| mistral-nano | 1.0 | 37500 | 29152 | 78.40 | 84.50 | 127.83 | 12.68 |
| decider | 32.8 | 1177694 | 217 | 84.67 | 86.81 | 108.89 | 23.55 |
| decider-flash | 30.8 | 1055448 | 197 | 52.56 | 47.92 | 69.86 | 10.55 |
| liquid-d1.2 | 31.2 | 1156357 | 0 | 47.83 | 47.24 | 56.23 | 23.13 |
| scaledown | 1.0 | 30062 | 0 | 80.39 | 82.07 | 113.21 | 1.20 |
| gliformer-0.4b | 155.6 | 0 | 0 | 73.19 | 72.98 | 73.73 | 16.22 |
| gliner-relex-large | 155.6 | 0 | 0 | 43.60 | 43.76 | 45.81 | 9.72 |
| gliner2.5-base | 155.6 | 0 | 0 | 22.54 | 22.45 | 22.97 | 4.99 |

## Recall by field (facts the document supports)

| Run | name | industry | founded_year | employee_count | headquarters.city | headquarters.country | parent | person | title | start_year | target | year | price_usd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | 97% | 97% | 96% | 96% | 95% | 97% | 97% | 88% | 96% | 89% | 97% | 97% | 97% |
| glm-5.3-flash-prompt | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 95% | 100% | 96% | 100% | 100% | 100% |
| haiku | 94% | 95% | 92% | 94% | 95% | 96% | 96% | 86% | 94% | 86% | 95% | 91% | 95% |
| luna | 100% | 99% | 83% | 98% | 99% | 99% | 99% | 89% | 96% | 88% | 98% | 93% | 99% |
| minimax-m3.1-flash | 100% | 100% | 99% | 99% | 100% | 100% | 100% | 98% | 99% | 97% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 99% | 100% | 100% | 100% | 100% | 92% | 100% | 93% | 100% | 100% | 100% |
| decider | 100% | 43% | 63% | 45% | 100% | 100% | 88% | 100% | 42% | 75% | 98% | 69% | 0% |
| decider-flash | 100% | 20% | 43% | 25% | 38% | 40% | 45% | 97% | 50% | 58% | 99% | 63% | 0% |
| liquid-d1.2 | 92% | 27% | 53% | 53% | 74% | 78% | 71% | 82% | 52% | 61% | 80% | 55% | 54% |
| scaledown | 78% | 31% | 60% | 70% | 78% | 76% | 76% | 80% | 54% | 74% | 81% | 75% | 80% |
| gliformer-0.4b | 100% | 10% | 32% | 8% | 58% | 62% | 59% | 77% | 45% | 48% | 84% | 50% | 0% |
| gliner-relex-large | 100% | 9% | 42% | 6% | 71% | 67% | 52% | 72% | 48% | 43% | 95% | 57% | 0% |
| gliner2.5-base | 99% | 23% | 28% | 7% | 34% | 37% | 24% | 34% | 21% | 14% | 42% | 25% | 0% |

## Hallucination by field (value returned where the document supports none)

| Run | industry | founded_year | employee_count | headquarters.city | headquarters.country | parent | title | start_year | year | price_usd |
|---|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | 8% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| glm-5.3-flash-prompt | 3% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| haiku | 3% | 0% | 0% | 1% | 0% | 0% | 0% | 0% | 0% | 0% |
| luna | 12% | 1% | 0% | 1% | 4% | 0% | 0% | 1% | 2% | 0% |
| minimax-m3.1-flash | 38% | 1% | 1% | 0% | 2% | 0% | 17% | 2% | 0% | 0% |
| mistral-nano | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| decider | 31% | 15% | 32% | 31% | 47% | 21% | 4% | 19% | 20% | 2% |
| decider-flash | 2% | 2% | 6% | 24% | 26% | 2% | 60% | 27% | 2% | 0% |
| liquid-d1.2 | 3% | 0% | 8% | 28% | 8% | 1% | 70% | 7% | 0% | 0% |
| scaledown | 1% | 7% | 6% | 6% | 7% | 0% | 72% | 32% | 0% | 0% |
| gliformer-0.4b | 86% | 69% | 85% | 57% | 46% | 39% | 83% | 75% | 62% | 44% |
| gliner-relex-large | 61% | 42% | 76% | 28% | 20% | 25% | 39% | 28% | 54% | 50% |
| gliner2.5-base | 93% | 50% | 81% | 26% | 26% | 36% | 39% | 28% | 8% | 38% |
