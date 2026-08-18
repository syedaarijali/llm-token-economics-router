import asyncio
import hashlib
import logging
import time
import uuid
from src.database import Repository
from src.models import ProviderError
from src.pricing import PricingCatalog
from src.router import ModelRouter
from src.schemas import GenerateResponse, RouteRequest

log = logging.getLogger(__name__)

class GatewayService:
    def __init__(self, router: ModelRouter, catalog: PricingCatalog, provider, repository: Repository,
                 timeout: float = 15, retries: int = 2):
        self.router, self.catalog, self.provider, self.repository = router, catalog, provider, repository
        self.timeout, self.retries = timeout, retries

    async def generate(self, request: RouteRequest) -> GenerateResponse:
        decision = self.router.route(request)
        candidates = [decision.selected_model, *decision.fallback_models]
        started = time.perf_counter()
        last_error = None
        used_model = candidates[0]
        fallback_used = False
        result = None
        for index, model_name in enumerate(candidates):
            for attempt in range(self.retries + 1):
                try:
                    result = await asyncio.wait_for(self.provider.generate(model_name, request.prompt, self.timeout), self.timeout)
                    used_model, fallback_used = model_name, index > 0
                    break
                except (ProviderError, asyncio.TimeoutError) as exc:
                    last_error = exc
                    log.warning("provider_attempt_failed", extra={"model": model_name, "attempt": attempt + 1})
            if result: break
        if result is None:
            raise ProviderError(f"All provider attempts failed: {last_error}")
        elapsed = time.perf_counter() - started
        model = self.catalog.get(used_model)
        cost = self.catalog.estimate_cost(model, result.input_tokens, result.output_tokens)
        decision.selected_model = used_model
        decision.estimated_cost = cost
        response = GenerateResponse(request_id=str(uuid.uuid4()), output=result.text, decision=decision,
            input_tokens=result.input_tokens, output_tokens=result.output_tokens, estimated_cost=cost,
            measured_latency_seconds=round(elapsed, 6), fallback_used=fallback_used)
        self.repository.save({"id": response.request_id,
            "prompt_hash": hashlib.sha256(request.prompt.encode()).hexdigest(), "model_used": used_model,
            "strategy": request.strategy.value, "optimization": request.optimization.value,
            "category": decision.category, "difficulty": decision.difficulty.value,
            "input_tokens": result.input_tokens, "output_tokens": result.output_tokens, "estimated_cost": cost,
            "measured_latency_seconds": response.measured_latency_seconds, "quality_score": None,
            "routing_success": 1, "fallback_used": int(fallback_used), "metrics_kind": response.metrics_kind,
            "decision_json": decision.model_dump(mode="json")})
        log.info("request_completed", extra={"request_id": response.request_id, "model": used_model, "cost": cost})
        return response
