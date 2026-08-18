from functools import lru_cache
from src.config import get_settings
from src.database import Repository
from src.models import MockProvider
from src.pricing import PricingCatalog
from src.router import ModelRouter
from src.services import GatewayService

@lru_cache
def catalog():
    settings = get_settings()
    return PricingCatalog(settings.resolve(settings.model_config_path))

@lru_cache
def repository():
    settings = get_settings()
    return Repository(settings.resolve(settings.database_path))

@lru_cache
def router(): return ModelRouter(catalog())

@lru_cache
def gateway():
    settings = get_settings()
    if settings.provider_mode != "mock":
        raise RuntimeError("Only mock provider is bundled; implement a provider adapter before selecting real mode")
    return GatewayService(router(), catalog(), MockProvider(), repository(), settings.request_timeout_seconds, settings.max_retries)
