from src.pricing import PricingCatalog
from src.router.classifier import classify_category, classify_complexity, estimate_tokens
from src.schemas import Difficulty, ModelConfig, Optimization, RouteDecision, RouteRequest, RoutingStrategy

DIFFICULTY_FACTOR = {Difficulty.easy: 0.02, Difficulty.medium: 0.0, Difficulty.hard: -0.05}
TIER_RANK = {"small": 0, "mid": 1, "premium": 2}

class NoEligibleModelError(ValueError):
    pass

class ModelRouter:
    def __init__(self, catalog: PricingCatalog):
        self.catalog = catalog

    def predicted_quality(self, model: ModelConfig, difficulty: Difficulty, category: str) -> float:
        capability_gap = {Difficulty.easy: 0, Difficulty.medium: 1, Difficulty.hard: 2}[difficulty] - TIER_RANK[model.tier]
        penalty = max(0, capability_gap) * 0.12
        category_adjustment = 0.015 if category in {"classification", "information_extraction"} else 0
        return max(0, min(1, model.historical_quality_score + DIFFICULTY_FACTOR[difficulty] - penalty + category_adjustment))

    def route(self, request: RouteRequest) -> RouteDecision:
        category = request.category or classify_category(request.prompt)
        difficulty = classify_complexity(request.prompt, category)
        input_tokens = estimate_tokens(request.prompt)
        rows = []
        for model in self.catalog.models:
            quality = self.predicted_quality(model, difficulty, category)
            cost = self.catalog.estimate_cost(model, input_tokens, request.expected_output_tokens)
            eligible = quality >= request.minimum_quality and (request.maximum_cost is None or cost <= request.maximum_cost)
            rows.append((model, quality, cost, eligible))

        if request.strategy == RoutingStrategy.baseline:
            selected = max(rows, key=lambda row: (TIER_RANK[row[0].tier], row[1]))
        elif request.strategy == RoutingStrategy.rule_based:
            target = {Difficulty.easy: "small", Difficulty.medium: "mid", Difficulty.hard: "premium"}[difficulty]
            candidates = [row for row in rows if row[0].tier == target and row[3]] or [row for row in rows if row[3]]
            if not candidates:
                raise NoEligibleModelError("No model satisfies the quality and cost constraints")
            selected = min(candidates, key=lambda row: row[2])
        else:
            candidates = [row for row in rows if row[3]]
            if not candidates:
                raise NoEligibleModelError("No model satisfies the quality and cost constraints")
            def utility(row):
                model, quality, cost, _ = row
                normalized_cost = cost / max(r[2] for r in rows) if max(r[2] for r in rows) else 0
                normalized_latency = model.average_latency_seconds / max(r[0].average_latency_seconds for r in rows)
                weights = {
                    Optimization.cheapest: (0.15, 0.75, 0.10), Optimization.balanced: (0.55, 0.30, 0.15),
                    Optimization.highest_quality: (0.85, 0.10, 0.05), Optimization.lowest_latency: (0.20, 0.10, 0.70),
                }[request.optimization]
                return weights[0] * quality - weights[1] * normalized_cost - weights[2] * normalized_latency
            selected = max(candidates, key=utility)

        model, quality, cost, eligible = selected
        fallbacks = [r[0].model_name for r in sorted(rows, key=lambda r: (-r[1], r[2])) if r[0] != model and r[3]]
        return RouteDecision(
            selected_model=model.model_name, strategy=request.strategy, category=category, difficulty=difficulty,
            predicted_quality=round(quality, 4), estimated_cost=cost,
            expected_latency_seconds=model.average_latency_seconds, constraints_satisfied=eligible,
            fallback_models=fallbacks,
            reason=[f"task difficulty: {difficulty.value}", f"task category: {category}",
                    f"predicted quality: {quality:.1%}", f"estimated cost: ${cost:.6f}",
                    f"expected latency: {model.average_latency_seconds:.2f}s", f"optimization: {request.optimization.value}"],
        )
