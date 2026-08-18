# Architecture

## Design goals

The system separates decisions, execution, and observation. Routing is deterministic and independently testable. Provider access sits behind an adapter. Economics are configuration. Every metric carries enough context to distinguish prediction, estimation, and measurement.

## Request lifecycle

1. Pydantic validates the request and its quality/cost constraints.
2. The classifier derives a category and easy/medium/hard complexity.
3. The router predicts each tier's quality and calculates expected cost from the pricing catalog.
4. Baseline, rule-based, or intelligent policy selects a model. Intelligent routing filters ineligible models before utility ranking.
5. The gateway invokes the provider with timeout and retry. On exhaustion it tries the next eligible fallback.
6. The gateway calculates cost from observed mock token counts and writes decision metadata to SQLite.
7. Analytics aggregates model usage, cost, tokens, latency, and strategy comparisons for the API and dashboard.

## Intelligent scoring

For eligible model `m`, the balanced utility is:

`0.55 × predicted_quality - 0.30 × normalized_cost - 0.15 × normalized_latency`

Cheapest, highest-quality, and lowest-latency modes change weights. Eligibility always requires predicted quality ≥ minimum quality and estimated cost ≤ optional budget. A no-solution state returns 422 rather than silently violating constraints.

## Data model

The `requests` table stores an opaque ID, prompt hash (never prompt text), chosen model, strategy, category, difficulty, tokens, estimated cost, measured duration, optional evaluation, outcome flags, metric kind, and serialized decision. SQLite is accessed through short-lived connections. PostgreSQL migration would replace the repository implementation without changing router or service interfaces.

## Provider boundary and reliability

`MockProvider.generate` matches the future real-provider adapter contract. The gateway owns retries, timeout, fallback order, measurement, and logging. Provider adapters should map HTTP 429 to `RateLimitError`, transient failures to `ProviderError`, return provider-reported usage, and avoid retrying invalid requests.

## Trust boundaries

User input is validated and length-limited. Prompts are hashed before storage. CORS is limited to the local dashboard origin. Production requires authentication/authorization, encrypted secrets, audit retention policy, output safety controls, network egress restrictions, and database migrations.

## Extensibility

- Add a model by editing YAML and implementing provider name mapping.
- Replace classifier heuristics behind the same two functions.
- Add evaluators while returning `metric_kind` provenance.
- Replace SQLite via the repository interface.
- Add OpenTelemetry around gateway and provider calls.
