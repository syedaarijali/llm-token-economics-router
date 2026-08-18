from pathlib import Path
import yaml
from src.schemas import ModelConfig

class PricingCatalog:
    def __init__(self, path: Path):
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        self.models = [ModelConfig.model_validate(item) for item in raw["models"]]
        if not self.models:
            raise ValueError("Pricing catalog must contain at least one model")

    def get(self, name: str) -> ModelConfig:
        return next(model for model in self.models if model.model_name == name)

    @staticmethod
    def estimate_cost(model: ModelConfig, input_tokens: int, output_tokens: int) -> float:
        return round((input_tokens * model.input_cost_per_1m_tokens +
                      output_tokens * model.output_cost_per_1m_tokens) / 1_000_000, 8)
