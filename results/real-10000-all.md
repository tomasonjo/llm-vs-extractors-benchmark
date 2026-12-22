# Results: real-10000-all

30 synthetic documents (template text), every run on the same documents. Every model is asked to extract and to infer; none is told to hold back.

## Quality

| Run | Lane | Stated recall | Normalised recall | Inferred recall | Hallucination | Decoy taken | Spurious values / doc | Schema valid | Failed docs |
|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | LLM | 91% | 93% | 93% | 1% | 0% | 0.00 | 93% | 2 |
| glm-5.3-flash-prompt | LLM | 97% | 100% | 99% | 1% | 0% | 0.00 | 100% | 0 |
| haiku | LLM | 97% | 100% | 97% | 0% | 0% | 0.10 | 100% | 0 |
| luna | LLM | 95% | 98% | 89% | 1% | 2% | 2.90 | 100% | 0 |
| minimax-m3.1-flash | LLM | 98% | 99% | 97% | 4% | 0% | 0.00 | 100% | 0 |
| mistral-nano | LLM | 97% | 100% | 100% | 0% | 0% | 0.00 | 100% | 0 |
| decider | Hosted extractor | 100% | 25% | 27% | 26% | 12% | 23.33 | 0% | 0 |
| decider-flash | Hosted extractor | 81% | 39% | 12% | 13% | 13% | 17.03 | 0% | 0 |
| liquid-d1.2 | Hosted extractor | 81% | 60% | 17% | 9% | 4% | 44.87 | 0% | 0 |
| scaledown | Hosted extractor | 89% | 75% | 42% | 10% | 13% | 3.53 | 0% | 0 |
| gliformer-0.4b | Local model | 74% | 28% | 15% | 50% | 31% | 28.00 | 0% | 0 |
| gliner-relex-large | Local model | 74% | 30% | 11% | 27% | 36% | 78.00 | 0% | 0 |
| gliner2.5-base | Local model | 49% | 21% | 15% | 36% | 20% | 16.87 | 0% | 0 |

## Stated versus inferred labelling

Overclaim: share of inferred or unsupported values labelled `stated`. Underclaim: share of stated values labelled `inferred`. Extractors cannot label, so everything they return counts as `stated`.

| Run | Inferred answered | Overclaim | Underclaim | Provenance accuracy | Evidence verbatim | Evidence supports value | Memory leak |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 93% | 10% | 0% | 97% | 100% | 100% | – |
| glm-5.3-flash-prompt | 99% | 13% | 1% | 97% | 100% | 100% | – |
| haiku | 98% | 29% | 0% | 94% | 98% | 99% | – |
| luna | 94% | 10% | 4% | 95% | 96% | 99% | – |
| minimax-m3.1-flash | 99% | 34% | 0% | 92% | 99% | 100% | – |
| mistral-nano | 100% | 7% | 1% | 98% | 100% | 100% | – |
| decider | 38% | 100% | 0% | 90% | 100% | 95% | – |
| decider-flash | 28% | 100% | 0% | 92% | 100% | 96% | – |
| liquid-d1.2 | 59% | 100% | 0% | 84% | 100% | 92% | – |
| scaledown | 77% | 100% | 0% | 81% | 100% | 88% | – |
| gliformer-0.4b | 76% | 100% | 0% | 80% | 100% | 78% | – |
| gliner-relex-large | 59% | 100% | 0% | 84% | 100% | 86% | – |
| gliner2.5-base | 54% | 100% | 0% | 80% | 100% | 80% | – |

## Inferred facts by inference type (recall)

arithmetic_multi needs two or more steps; multi_hop_2 goes city to region to country; currency converts euros with a stated rate.

| Run | classification | implication | arithmetic | arithmetic-multi | multi-hop | multi-hop-2 | currency |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 94% | 95% | 91% | 89% | 98% | 96% | 91% |
| glm-5.3-flash-prompt | 100% | 100% | 98% | 98% | 100% | 100% | 100% |
| haiku | 99% | 100% | 95% | 93% | 98% | 100% | 100% |
| luna | 90% | 99% | 93% | 69% | 98% | 100% | 100% |
| minimax-m3.1-flash | 96% | 100% | 98% | 95% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 99% | 99% | 100% | 100% | 100% |
| decider | 12% | 88% | 0% | 0% | 100% | 100% | 0% |
| decider-flash | 2% | 40% | 0% | 0% | 65% | 42% | 0% |
| liquid-d1.2 | 0% | 62% | 0% | 0% | 77% | 81% | 0% |
| scaledown | 10% | 77% | 75% | 19% | 95% | 77% | 55% |
| gliformer-0.4b | 0% | 51% | 0% | 0% | 63% | 73% | 0% |
| gliner-relex-large | 0% | 26% | 0% | 0% | 70% | 54% | 0% |
| gliner2.5-base | 22% | 18% | 0% | 0% | 37% | 44% | 0% |

## Accuracy on specific challenges

correction: an outdated value is given next to the right one. relocation: a former headquarters is named. succession: a predecessor is named. range: only a range is given, so the right answer is null. scaled_number: "12.4 thousand". passive: "was acquired by". cash_plus_stock: price given in two parts.

| Run | cash_plus_stock | correction | passive | range | relocation | scaled_number | succession |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 88% | 91% | 98% | 100% | 91% | 92% | 95% |
| glm-5.3-flash-prompt | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| haiku | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| luna | 100% | 99% | 100% | 100% | 100% | 98% | 99% |
| minimax-m3.1-flash | 100% | 100% | 100% | 100% | 100% | 100% | 99% |
| mistral-nano | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| decider | 0% | 100% | 100% | 23% | 100% | 0% | 60% |
| decider-flash | 0% | 76% | 90% | 32% | 21% | 0% | 66% |
| liquid-d1.2 | 0% | 82% | 74% | 14% | 80% | 75% | 68% |
| scaledown | 94% | 91% | 90% | 55% | 89% | 88% | 76% |
| gliformer-0.4b | 0% | 74% | 83% | 27% | 68% | 0% | 50% |
| gliner-relex-large | 0% | 51% | 79% | 23% | 58% | 0% | 56% |
| gliner2.5-base | 0% | 48% | 62% | 23% | 18% | 0% | 30% |

## Latency and cost

Latency is wall-clock per document, measured with several requests in flight, and includes every call a model needs. API cost uses list prices in models.toml; local cost is machine time at the placeholder hourly rate with no batching.

| Run | Calls / doc | Input tokens / doc | Output tokens / doc | Median s | Mean s | p95 s | $ / 1k docs |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 1.0 | 9274 | 35805 | 184.82 | 189.60 | 274.20 | 45.75 |
| glm-5.3-flash-prompt | 1.0 | 9356 | 32507 | 215.07 | 216.91 | 338.52 | 17.66 |
| haiku | 1.0 | 14897 | 12108 | 36.80 | 37.61 | 44.33 | 7.54 |
| luna | 1.0 | 8643 | 6071 | 33.36 | 33.60 | 42.11 | 3.90 |
| minimax-m3.1-flash | 1.0 | 8003 | 18340 | 92.39 | 92.72 | 129.66 | 12.20 |
| mistral-nano | 1.0 | 9420 | 26002 | 74.00 | 79.57 | 115.48 | 8.79 |
| decider | 32.2 | 257593 | 208 | 28.07 | 28.67 | 34.78 | 5.15 |
| decider-flash | 30.1 | 240205 | 203 | 9.96 | 11.10 | 18.70 | 2.40 |
| liquid-d1.2 | 31.1 | 268546 | 0 | 14.77 | 15.15 | 18.74 | 5.37 |
| scaledown | 1.0 | 8129 | 0 | 41.06 | 43.04 | 74.61 | 0.33 |
| gliformer-0.4b | 32.1 | 0 | 0 | 16.06 | 16.04 | 16.75 | 3.57 |
| gliner-relex-large | 32.1 | 0 | 0 | 9.38 | 9.45 | 10.02 | 2.10 |
| gliner2.5-base | 32.1 | 0 | 0 | 4.83 | 4.86 | 5.26 | 1.08 |

## Recall by field (facts the document supports)

| Run | name | industry | founded_year | employee_count | headquarters.city | headquarters.country | parent | person | title | start_year | target | year | price_usd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | 94% | 92% | 94% | 93% | 95% | 94% | 94% | 85% | 94% | 85% | 95% | 95% | 95% |
| glm-5.3-flash-prompt | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 92% | 100% | 92% | 100% | 100% | 100% |
| haiku | 99% | 100% | 98% | 99% | 100% | 100% | 100% | 90% | 99% | 91% | 100% | 100% | 100% |
| luna | 100% | 98% | 85% | 98% | 99% | 98% | 99% | 87% | 94% | 86% | 97% | 95% | 97% |
| minimax-m3.1-flash | 100% | 100% | 97% | 100% | 100% | 100% | 100% | 93% | 95% | 94% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 92% | 100% | 92% | 100% | 100% | 100% |
| decider | 100% | 44% | 63% | 45% | 100% | 99% | 88% | 100% | 44% | 76% | 100% | 71% | 0% |
| decider-flash | 100% | 30% | 47% | 27% | 40% | 46% | 56% | 97% | 56% | 66% | 98% | 67% | 0% |
| liquid-d1.2 | 89% | 30% | 52% | 48% | 76% | 80% | 67% | 81% | 53% | 58% | 80% | 57% | 56% |
| scaledown | 93% | 39% | 67% | 79% | 88% | 87% | 84% | 86% | 60% | 79% | 90% | 81% | 85% |
| gliformer-0.4b | 98% | 20% | 45% | 29% | 70% | 73% | 59% | 67% | 41% | 41% | 88% | 56% | 0% |
| gliner-relex-large | 100% | 15% | 45% | 20% | 75% | 70% | 48% | 70% | 42% | 38% | 91% | 60% | 0% |
| gliner2.5-base | 92% | 36% | 34% | 22% | 35% | 40% | 27% | 34% | 21% | 16% | 73% | 49% | 0% |

## Hallucination by field (value returned where the document supports none)

| Run | industry | founded_year | employee_count | headquarters.city | headquarters.country | parent | title | start_year | year | price_usd |
|---|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | 10% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| glm-5.3-flash-prompt | 6% | 0% | 0% | 0% | 0% | 0% | 0% | 1% | 0% | 0% |
| haiku | 1% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| luna | 6% | 1% | 0% | 0% | 4% | 0% | 0% | 1% | 0% | 0% |
| minimax-m3.1-flash | 28% | 0% | 1% | 0% | 1% | 0% | 15% | 1% | 0% | 0% |
| mistral-nano | 1% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| decider | 32% | 16% | 35% | 39% | 37% | 16% | 8% | 25% | 8% | 0% |
| decider-flash | 1% | 1% | 12% | 26% | 25% | 4% | 55% | 26% | 0% | 0% |
| liquid-d1.2 | 2% | 0% | 13% | 21% | 6% | 1% | 70% | 9% | 0% | 0% |
| scaledown | 3% | 10% | 10% | 4% | 6% | 0% | 77% | 32% | 10% | 0% |
| gliformer-0.4b | 42% | 59% | 64% | 47% | 38% | 39% | 68% | 60% | 80% | 37% |
| gliner-relex-large | 32% | 18% | 41% | 24% | 18% | 21% | 42% | 22% | 42% | 53% |
| gliner2.5-base | 56% | 30% | 41% | 29% | 26% | 36% | 34% | 29% | 20% | 51% |
