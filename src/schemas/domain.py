from enum import Enum
from typing import Any
from pydantic import BaseModel, Field, model_validator

class Difficulty(str, Enum):
    easy = "easy"
    medium = "medium"
    hard = "hard"

class RoutingStrategy(str, Enum):
    baseline = "baseline"
    rule_based = "rule_based"
    intelligent = "intelligent"

class Optimization(str, Enum):
    cheapest = "cheapest"
    balanced = "balanced"
    highest_quality = "highest_quality"
    lowest_latency = "lowest_latency"

class ModelConfig(BaseModel):
    model_name: str
    tier: str
    input_cost_per_1m_tokens: float = Field(ge=0)
    output_cost_per_1m_tokens: float = Field(ge=0)
    average_latency_seconds: float = Field(gt=0)
    historical_quality_score: float = Field(ge=0, le=1)
    max_complexity: Difficulty

class RouteRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=50_000)
    category: str | None = None
    strategy: RoutingStrategy = RoutingStrategy.intelligent
    optimization: Optimization = Optimization.balanced
    minimum_quality: float = Field(default=0.75, ge=0, le=1)
    maximum_cost: float | None = Field(default=None, gt=0)
    expected_output_tokens: int = Field(default=250, ge=1, le=100_000)

class RouteDecision(BaseModel):
    selected_model: str
    strategy: RoutingStrategy
    category: str
    difficulty: Difficulty
    predicted_quality: float
    estimated_cost: float
    expected_latency_seconds: float
    reason: list[str]
    constraints_satisfied: bool
    fallback_models: list[str] = Field(default_factory=list)

class GenerateResponse(BaseModel):
    request_id: str
    output: str
    decision: RouteDecision
    input_tokens: int
    output_tokens: int
    estimated_cost: float
    measured_latency_seconds: float
    quality_score: float | None = None
    metrics_kind: str = "mock_measured_latency_and_estimated_cost"
    fallback_used: bool = False

class EvaluationRequest(BaseModel):
    prediction: Any
    reference: Any
    method: str = "auto"

class EvaluationResult(BaseModel):
    score: float
    method: str
    metric_kind: str
