# Learning Guide

This guide follows one request through the repository and highlights the engineering ideas a junior AI engineer should understand.

## 1. Model routing

Routing is a constrained optimization problem. First reject models that cannot meet minimum predicted quality or maximum estimated cost. Then rank remaining models according to the user's preference. This is safer than blending constraints into one score: a cheap model cannot “compensate” for missing a hard quality floor.

`src/router/classifier.py` detects category keywords and assigns complexity from length, task markers, and category. `src/router/engine.py` implements baseline, rules, and weighted utility. Start here and inspect `RouteDecision.reason`; explainability is part of the API contract.

## 2. Token pricing

Models charge differently for input and output tokens. `src/pricing/catalog.py` loads `config/models.yaml` and applies the per-million-token formula. Routing uses an expected output count; generation recalculates cost with observed mock counts. Real adapters should use provider usage metadata and the correct tokenizer when metadata is absent.

## 3. Quality prediction versus evaluation

Predicted quality is a prior used before generation. Evaluation is evidence gathered after output exists. Never label the former as measured accuracy. `src/evaluators/core.py` implements deterministic and exact checks, plus a plainly labeled lexical proxy. Subjective LLM judging is disabled without a real provider because a mock score would be misleading.

## 4. API architecture

FastAPI in `src/api/main.py` validates schemas, maps domain failures to HTTP status codes, and delegates work. `dependencies.py` constructs shared catalog, router, database, and service objects. Domain logic does not depend on HTTP, so unit tests remain fast.

## 5. Database design

`src/database/repository.py` creates a compact SQLite event table. Each generation is append-only. Prompt text is not stored, only a SHA-256 hash. This supports aggregate analysis with less data exposure, though hashes do not make predictable prompts anonymous. Production systems need keyed hashing or prompt IDs, retention controls, migrations, and PostgreSQL under concurrency.

## 6. Routing optimization

The intelligent router normalizes cost and latency across the candidate set, then applies preference-specific weights. Normalization prevents dollars and seconds from overwhelming a 0–1 quality value. Validate weights on representative traffic and use holdout data; do not tune against the final benchmark.

## 7. Evaluation workflow

The 120-task corpus covers eight categories and three difficulties. Each task should gain a reference or rubric appropriate to its type. Structured output uses schema/deterministic checks; classification often uses exact match/F1; free-form tasks need calibrated human or LLM judge rubrics. Record evaluator version, raw output, seeds, retries, and confidence intervals.

## 8. Important design decisions

- **Mock-first:** a clean clone runs without credentials.
- **Configuration-owned economics:** prices change independently of code.
- **Hard constraints before utility:** user requirements are not silently traded away.
- **Metric provenance:** fields state estimated, predicted, mock, or measured status.
- **Fallback only among eligible models:** reliability does not bypass policy.
- **Prompt minimization:** request logs omit raw prompts.

## Suggested exercises

1. Add a provider adapter and map its rate-limit response.
2. Replace heuristic token estimation with the provider tokenizer.
3. Add JSON Schema validation and field-level partial credit.
4. Run paired baseline/intelligent traffic and compute bootstrap confidence intervals.
5. Add a circuit breaker and PostgreSQL repository.
