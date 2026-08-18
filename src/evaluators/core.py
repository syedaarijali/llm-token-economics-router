import json
import re
from collections import Counter
from src.schemas import EvaluationResult

def _tokens(value) -> list[str]:
    return re.findall(r"\w+", str(value).lower())

def evaluate(prediction, reference, method: str = "auto") -> EvaluationResult:
    selected = method
    if method == "auto":
        selected = "deterministic" if isinstance(reference, (dict, list)) else "exact_match"
    if selected == "deterministic":
        try:
            pred = json.loads(prediction) if isinstance(prediction, str) else prediction
            score = float(pred == reference)
        except (json.JSONDecodeError, TypeError):
            score = 0.0
        kind = "measured_deterministic"
    elif selected == "exact_match":
        score = float(str(prediction).strip().lower() == str(reference).strip().lower())
        kind = "measured_exact_match"
    elif selected == "semantic_similarity":
        a, b = Counter(_tokens(prediction)), Counter(_tokens(reference))
        overlap = sum((a & b).values())
        score = (2 * overlap / (sum(a.values()) + sum(b.values()))) if a or b else 1.0
        kind = "estimated_lexical_proxy_not_embedding_similarity"
    elif selected == "llm_judge":
        raise ValueError("LLM-as-a-judge requires a configured real provider; unavailable in mock mode")
    else:
        raise ValueError(f"Unknown evaluation method: {selected}")
    return EvaluationResult(score=round(score, 4), method=selected, metric_kind=kind)
