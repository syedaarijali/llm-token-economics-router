# LLM Token Economics & Intelligent Model Router

A production-style, offline-runnable AI gateway that selects the least expensive model tier able to meet a request's quality target. It gives teams a testable place to study cost/quality/latency trade-offs before connecting real providers.

> **Measurement disclosure:** the bundled provider is deterministic and mock. Configured prices, historical quality, expected latency, routed cost, and benchmark simulations are **estimates**. Only locally observed gateway duration and deterministic evaluator results are measured. This repository includes no fabricated benchmark results.

## Business problem

Sending every request to the strongest model is simple but wasteful. Sending everything to a small model risks quality. This gateway analyzes task category and complexity, applies user quality/budget constraints, and compares three routing policies:

| Router | Decision policy | Intended use |
|---|---|---|
| Baseline | Always strongest tier | Control group |
| Rule-based | Easy→small, medium→mid, hard→premium | Interpretable default |
| Intelligent | Constraint filter plus weighted quality/cost/latency utility | Optimization |

## Architecture

```mermaid
flowchart LR
  U[Client] --> A[FastAPI gateway]
  A --> C[Category + complexity classifier]
  C --> R[Routing strategies]
  P[models.yaml pricing + capabilities] --> R
  R --> M[Mock provider / adapter boundary]
  M --> E[Evaluators]
  M --> D[(SQLite request log)]
  D --> X[Analytics service]
  X --> S[Streamlit dashboard]
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for component and data-flow details.

## Quick start

Python 3.11+:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python scripts_generate_benchmark.py
uvicorn src.api.main:app --reload
```

In a second terminal:

```bash
streamlit run src/dashboard/app.py
```

Open API docs at `http://localhost:8000/docs` and the dashboard at `http://localhost:8501`.

Docker alternative: `docker compose up --build`.

## Demo

```bash
curl -X POST http://localhost:8000/route -H "Content-Type: application/json" -d \
  '{"prompt":"Analyze the risks in this launch strategy","minimum_quality":0.85,"optimization":"balanced"}'

curl -X POST http://localhost:8000/generate -H "Content-Type: application/json" -d \
  '{"prompt":"Extract names and dates as JSON","strategy":"intelligent","optimization":"cheapest"}'
```

Endpoints: `POST /route`, `POST /generate`, `POST /evaluate`, `GET /models`, `GET /metrics`, `GET /routing-stats`, and `GET /health`.

## Model economics

All economics live in `config/models.yaml`; prices are never spread through application code. Replace example prices and capability priors with provider-published prices and validated internal evaluation data. Cost is calculated as:

`input_tokens × input_price / 1M + output_tokens × output_price / 1M`

## Evaluation methodology

The framework supports exact match, deterministic JSON/list validation, and a lexical-overlap proxy explicitly labeled as an estimate. `llm_judge` intentionally fails in mock mode instead of inventing a judgment. Add a real judge adapter, fixed rubric, blinded samples, and judge calibration before using it.

`data/benchmark.json` contains 120 inputs across eight categories and three difficulty levels. It contains no scores. `simulate_routing` compares decisions using configuration-derived predicted values and labels each row `simulation_from_config_not_empirical_benchmark`.

## Benchmark and cost-saving results

No empirical results are claimed. After configuring real provider adapters, run the corpus, store raw outputs and evaluator evidence, then report confidence intervals and failures. The dashboard computes cost reduction and quality degradation only from logged data; average evaluation remains `N/A` when no measured evaluation was attached.

## Reliability and security

The gateway provides bounded retries, per-call timeout, eligible fallback ordering, explicit 422/503 errors, structured context in logs, SQLite transactional writes, input limits, environment settings, and rate-limit-aware exception types. For production, add authentication, tenant quotas, secret management, distributed rate limiting, tracing, migrations, and provider-specific circuit breakers.

## Testing

```bash
pytest --cov=src --cov-report=term-missing
```

Tests cover classification, category detection, all major routing behavior, constraints, pricing, fallback, API endpoints, and evaluation. CI also builds the Docker image.

## Dashboard screenshots

> **Dashboard overview placeholder:** capture the running dashboard after generating representative, clearly labeled test traffic. The live UI includes KPI cards, model usage, cost by model, task categories, and the baseline comparison table.

## Limitations

- Heuristic token counts are not provider tokenizers.
- Historical quality is a configurable prior, not a guarantee.
- The mock provider validates infrastructure, not answer quality.
- SQLite suits a local/single-node demo; use PostgreSQL for concurrent production workloads.
- The lexical proxy is not embedding-based semantic similarity.
- Cost budgets are per request and based on expected output length at routing time.

## Repository map

`src/api` HTTP surface; `src/router` classification and policies; `src/models` provider boundary; `src/evaluators` scoring; `src/pricing` catalog; `src/database` persistence; `src/analytics` aggregation; `src/services` orchestration and benchmark tools; `src/dashboard` UI; `tests` verification.
