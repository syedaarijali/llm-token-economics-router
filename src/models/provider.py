import asyncio
import hashlib
from dataclasses import dataclass
from src.router.classifier import estimate_tokens

class ProviderError(RuntimeError): pass
class RateLimitError(ProviderError): pass

@dataclass
class ProviderResult:
    text: str
    input_tokens: int
    output_tokens: int

class MockProvider:
    """Deterministic offline provider. It never claims to be a real LLM."""
    async def generate(self, model: str, prompt: str, timeout: float) -> ProviderResult:
        if "[FAIL_PROVIDER]" in prompt:
            raise ProviderError("Deliberate mock provider failure")
        await asyncio.sleep(0)
        digest = hashlib.sha256(f"{model}:{prompt}".encode()).hexdigest()[:10]
        category_hint = prompt.strip().replace("\n", " ")[:180]
        text = f"[MOCK RESPONSE | {model} | {digest}] Processed request: {category_hint}"
        return ProviderResult(text=text, input_tokens=estimate_tokens(prompt), output_tokens=estimate_tokens(text))
