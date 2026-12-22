# Results: real-2500-all

30 synthetic documents (template text), every run on the same documents. Every model is asked to extract and to infer; none is told to hold back.

## Quality

| Run | Lane | Stated recall | Normalised recall | Inferred recall | Hallucination | Decoy taken | Spurious values / doc | Schema valid | Failed docs |
|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | LLM | 99% | 100% | 100% | 2% | 0% | 0.00 | 100% | 0 |
| glm-5.3-flash-prompt | LLM | 100% | 100% | 100% | 2% | 0% | 0.03 | 100% | 0 |
| haiku | LLM | 97% | 100% | 96% | 0% | 0% | 0.03 | 100% | 0 |
| luna | LLM | 97% | 100% | 94% | 0% | 0% | 0.00 | 100% | 0 |
| minimax-m3.1-flash | LLM | 99% | 100% | 98% | 6% | 1% | 0.07 | 100% | 0 |
| mistral-nano | LLM | 99% | 99% | 100% | 1% | 0% | 0.00 | 100% | 0 |
| decider | Hosted extractor | 99% | 28% | 23% | 25% | 10% | 4.20 | 7% | 0 |
| decider-flash | Hosted extractor | 85% | 48% | 15% | 16% | 14% | 3.30 | 3% | 0 |
| liquid-d1.2 | Hosted extractor | 98% | 74% | 21% | 13% | 5% | 15.37 | 7% | 0 |
| scaledown | Hosted extractor | 69% | 61% | 25% | 26% | 18% | 2.23 | 23% | 0 |
| gliformer-0.4b | Local model | 73% | 34% | 15% | 49% | 30% | 6.30 | 0% | 0 |
| gliner-relex-large | Local model | 77% | 34% | 10% | 30% | 27% | 21.20 | 0% | 0 |
| gliner2.5-base | Local model | 47% | 10% | 11% | 41% | 17% | 3.90 | 10% | 0 |

## Stated versus inferred labelling

Overclaim: share of inferred or unsupported values labelled `stated`. Underclaim: share of stated values labelled `inferred`. Extractors cannot label, so everything they return counts as `stated`.

| Run | Inferred answered | Overclaim | Underclaim | Provenance accuracy | Evidence verbatim | Evidence supports value | Memory leak |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 100% | 6% | 0% | 99% | 100% | 100% | – |
| glm-5.3-flash-prompt | 100% | 10% | 0% | 98% | 100% | 100% | – |
| haiku | 97% | 15% | 0% | 97% | 99% | 99% | – |
| luna | 95% | 7% | 3% | 96% | 100% | 100% | – |
| minimax-m3.1-flash | 100% | 26% | 0% | 94% | 100% | 100% | – |
| mistral-nano | 100% | 6% | 1% | 98% | 100% | 100% | – |
| decider | 43% | 100% | 0% | 90% | 100% | 96% | – |
| decider-flash | 39% | 100% | 0% | 91% | 100% | 96% | – |
| liquid-d1.2 | 70% | 100% | 0% | 85% | 100% | 93% | – |
| scaledown | 60% | 100% | 0% | 84% | 100% | 89% | – |
| gliformer-0.4b | 78% | 100% | 0% | 81% | 100% | 76% | – |
| gliner-relex-large | 56% | 100% | 0% | 86% | 100% | 87% | – |
| gliner2.5-base | 49% | 100% | 0% | 83% | 100% | 74% | – |

## Inferred facts by inference type (recall)

arithmetic_multi needs two or more steps; multi_hop_2 goes city to region to country; currency converts euros with a stated rate.

| Run | classification | implication | arithmetic | arithmetic-multi | multi-hop | multi-hop-2 | currency |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 100% | 100% | 98% | 100% | 100% | 100% | 100% |
| glm-5.3-flash-prompt | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| haiku | 97% | 100% | 95% | 93% | 100% | 100% | 100% |
| luna | 95% | 100% | 96% | 83% | 100% | 100% | 100% |
| minimax-m3.1-flash | 100% | 100% | 95% | 98% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| decider | 2% | 100% | 0% | 0% | 100% | 92% | 0% |
| decider-flash | 0% | 65% | 0% | 0% | 85% | 33% | 0% |
| liquid-d1.2 | 0% | 83% | 0% | 0% | 100% | 100% | 0% |
| scaledown | 12% | 22% | 40% | 2% | 69% | 58% | 0% |
| gliformer-0.4b | 0% | 61% | 0% | 0% | 85% | 42% | 0% |
| gliner-relex-large | 0% | 22% | 0% | 0% | 69% | 50% | 0% |
| gliner2.5-base | 19% | 13% | 0% | 0% | 46% | 25% | 0% |

## Accuracy on specific challenges

correction: an outdated value is given next to the right one. relocation: a former headquarters is named. succession: a predecessor is named. range: only a range is given, so the right answer is null. scaled_number: "12.4 thousand". passive: "was acquired by". cash_plus_stock: price given in two parts.

| Run | cash_plus_stock | correction | passive | range | relocation | scaled_number | succession |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| glm-5.3-flash-prompt | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| haiku | 100% | 100% | 100% | 100% | 100% | 100% | 98% |
| luna | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| minimax-m3.1-flash | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| decider | 0% | 100% | 92% | 33% | 100% | 0% | 50% |
| decider-flash | 0% | 97% | 100% | 33% | 50% | 0% | 80% |
| liquid-d1.2 | 0% | 97% | 100% | 0% | 100% | 87% | 91% |
| scaledown | 0% | 53% | 75% | 33% | 59% | 73% | 61% |
| gliformer-0.4b | 0% | 62% | 67% | 11% | 71% | 0% | 55% |
| gliner-relex-large | 0% | 62% | 100% | 11% | 59% | 0% | 52% |
| gliner2.5-base | 0% | 41% | 83% | 22% | 9% | 0% | 11% |

## Latency and cost

Latency is wall-clock per document, measured with several requests in flight, and includes every call a model needs. API cost uses list prices in models.toml; local cost is machine time at the placeholder hourly rate with no batching.

| Run | Calls / doc | Input tokens / doc | Output tokens / doc | Median s | Mean s | p95 s | $ / 1k docs |
|---|---|---|---|---|---|---|---|
| deepseek-flash | 1.0 | 3744 | 13829 | 83.07 | 83.52 | 127.53 | 17.72 |
| glm-5.3-flash-prompt | 1.0 | 3792 | 8807 | 53.77 | 59.54 | 96.96 | 4.97 |
| haiku | 1.0 | 5748 | 3295 | 10.94 | 11.05 | 13.54 | 2.22 |
| luna | 1.0 | 3141 | 1875 | 10.55 | 10.70 | 13.47 | 1.25 |
| minimax-m3.1-flash | 1.0 | 2561 | 5276 | 25.23 | 29.27 | 68.85 | 3.55 |
| mistral-nano | 1.0 | 3803 | 8288 | 27.99 | 28.19 | 54.02 | 2.89 |
| decider | 8.6 | 19214 | 51 | 3.19 | 3.26 | 4.44 | 0.38 |
| decider-flash | 8.3 | 18697 | 50 | 1.89 | 1.95 | 2.42 | 0.19 |
| liquid-d1.2 | 9.9 | 28451 | 0 | 2.89 | 3.09 | 4.92 | 0.57 |
| scaledown | 1.0 | 2385 | 0 | 9.20 | 10.47 | 22.84 | 0.10 |
| gliformer-0.4b | 8.7 | 0 | 0 | 4.15 | 4.14 | 4.56 | 0.92 |
| gliner-relex-large | 8.7 | 0 | 0 | 2.40 | 2.40 | 2.63 | 0.53 |
| gliner2.5-base | 8.7 | 0 | 0 | 1.29 | 1.28 | 1.45 | 0.29 |

## Recall by field (facts the document supports)

| Run | name | industry | founded_year | employee_count | headquarters.city | headquarters.country | parent | person | title | start_year | target | year | price_usd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 95% | 100% | 97% | 100% | 100% | 100% |
| glm-5.3-flash-prompt | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 98% | 100% | 100% | 100% | 100% | 100% |
| haiku | 100% | 100% | 98% | 100% | 100% | 100% | 100% | 90% | 97% | 92% | 100% | 100% | 100% |
| luna | 100% | 100% | 95% | 100% | 100% | 100% | 100% | 90% | 97% | 89% | 100% | 100% | 100% |
| minimax-m3.1-flash | 100% | 100% | 96% | 100% | 100% | 100% | 100% | 97% | 100% | 98% | 100% | 100% | 100% |
| mistral-nano | 100% | 100% | 100% | 99% | 100% | 100% | 100% | 97% | 100% | 99% | 100% | 100% | 100% |
| decider | 100% | 53% | 58% | 49% | 100% | 99% | 96% | 100% | 44% | 74% | 97% | 67% | 0% |
| decider-flash | 100% | 53% | 52% | 31% | 45% | 59% | 71% | 99% | 63% | 71% | 100% | 70% | 0% |
| liquid-d1.2 | 97% | 52% | 57% | 65% | 98% | 98% | 92% | 99% | 68% | 73% | 100% | 70% | 58% |
| scaledown | 88% | 37% | 43% | 62% | 66% | 59% | 42% | 68% | 51% | 51% | 87% | 63% | 48% |
| gliformer-0.4b | 96% | 34% | 40% | 27% | 71% | 69% | 60% | 72% | 47% | 39% | 84% | 52% | 0% |
| gliner-relex-large | 100% | 25% | 44% | 26% | 76% | 82% | 50% | 70% | 44% | 40% | 100% | 70% | 0% |
| gliner2.5-base | 95% | 30% | 25% | 15% | 29% | 30% | 25% | 33% | 15% | 15% | 76% | 59% | 0% |

## Hallucination by field (value returned where the document supports none)

| Run | industry | founded_year | employee_count | headquarters.city | headquarters.country | parent | title | start_year | year | price_usd |
|---|---|---|---|---|---|---|---|---|---|---|
| deepseek-flash | 21% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| glm-5.3-flash-prompt | 18% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| haiku | 3% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| luna | 3% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| minimax-m3.1-flash | 47% | 0% | 4% | 0% | 2% | 0% | 0% | 0% | 0% | 0% |
| mistral-nano | 11% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| decider | 24% | 20% | 30% | 39% | 60% | 5% | 0% | 25% | 18% | 0% |
| decider-flash | 5% | 3% | 12% | 41% | 30% | 4% | 30% | 28% | 0% | 0% |
| liquid-d1.2 | 0% | 0% | 20% | 34% | 14% | 1% | 80% | 12% | 0% | 0% |
| scaledown | 42% | 30% | 34% | 30% | 23% | 1% | 80% | 28% | 45% | 0% |
| gliformer-0.4b | 58% | 77% | 66% | 41% | 35% | 29% | 60% | 59% | 64% | 29% |
| gliner-relex-large | 47% | 43% | 43% | 25% | 19% | 22% | 40% | 9% | 45% | 29% |
| gliner2.5-base | 68% | 47% | 50% | 32% | 35% | 33% | 60% | 25% | 18% | 57% |
