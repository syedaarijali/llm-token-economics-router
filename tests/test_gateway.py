import pytest
from pathlib import Path
from src.database import Repository
from src.models.provider import MockProvider, ProviderError
from src.services import GatewayService
from src.schemas import RouteRequest

class FailsFirstModel(MockProvider):
    async def generate(self, model, prompt, timeout):
        if model == "economy-small": raise ProviderError("fail")
        return await super().generate(model, prompt, timeout)

@pytest.mark.asyncio
async def test_fallback(router, catalog, tmp_path: Path):
    service = GatewayService(router, catalog, FailsFirstModel(), Repository(tmp_path / "test.db"), retries=0)
    result = await service.generate(RouteRequest(prompt="Summarize this note", minimum_quality=.7))
    assert result.fallback_used
    assert result.decision.selected_model != "economy-small"
