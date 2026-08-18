import pytest
from pathlib import Path
from src.pricing import PricingCatalog
from src.router import ModelRouter

@pytest.fixture
def catalog():
    return PricingCatalog(Path(__file__).parents[1] / "config/models.yaml")

@pytest.fixture
def router(catalog):
    return ModelRouter(catalog)
