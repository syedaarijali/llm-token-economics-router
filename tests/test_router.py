import pytest
from src.router.classifier import classify_category, classify_complexity
from src.router import NoEligibleModelError
from src.schemas import Difficulty, RouteRequest, RoutingStrategy

def test_complexity_classification():
    assert classify_complexity("Summarize this note") == Difficulty.easy
    assert classify_complexity("Analyze and compare this business strategy with trade-offs") == Difficulty.hard

def test_category_classification():
    assert classify_category("Extract names and dates") == "information_extraction"

def test_baseline_uses_premium(router):
    result = router.route(RouteRequest(prompt="Say hello", strategy=RoutingStrategy.baseline))
    assert result.selected_model == "premium-large"

def test_rule_router_easy_uses_small(router):
    result = router.route(RouteRequest(prompt="Summarize this note", strategy=RoutingStrategy.rule_based, minimum_quality=.7))
    assert result.selected_model == "economy-small"

def test_impossible_budget_fails(router):
    with pytest.raises(NoEligibleModelError):
        router.route(RouteRequest(prompt="Design a complex strategy architecture", maximum_cost=.000001, minimum_quality=.99))

def test_cost_calculation(catalog):
    model = catalog.get("economy-small")
    assert catalog.estimate_cost(model, 1_000_000, 1_000_000) == .75
