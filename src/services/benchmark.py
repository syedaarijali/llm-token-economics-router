import json
from pathlib import Path
from src.pricing import PricingCatalog
from src.router import ModelRouter
from src.schemas import RouteRequest, RoutingStrategy

def load_benchmark(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if len(data) < 100: raise ValueError("Benchmark must contain at least 100 tasks")
    return data

def simulate_routing(path: Path, router: ModelRouter, catalog: PricingCatalog) -> list[dict]:
    """Compare decisions using predicted/configured values; never presents results as empirical output quality."""
    rows = []
    for task in load_benchmark(path):
        for strategy in RoutingStrategy:
            decision = router.route(RouteRequest(prompt=task["prompt"], category=task["category"], strategy=strategy,
                                                  minimum_quality=0.70, expected_output_tokens=250))
            rows.append({"task_id": task["id"], "strategy": strategy.value, "model": decision.selected_model,
                         "estimated_cost": decision.estimated_cost, "predicted_quality": decision.predicted_quality,
                         "expected_latency_seconds": decision.expected_latency_seconds,
                         "metric_kind": "simulation_from_config_not_empirical_benchmark"})
    return rows
