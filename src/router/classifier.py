import re
from src.schemas import Difficulty

CATEGORY_PATTERNS = {
    "sql_generation": ("sql", "query", "schema", "database"),
    "coding": ("code", "function", "debug", "python", "javascript", "algorithm"),
    "reasoning": ("reason", "prove", "logic", "step by step", "puzzle"),
    "business_analysis": ("strategy", "market", "business", "forecast", "recommend"),
    "information_extraction": ("extract", "entity", "fields", "names", "dates"),
    "classification": ("classify", "label", "sentiment", "category"),
    "structured_output": ("json", "yaml", "structured", "table"),
    "summarization": ("summarize", "summary", "condense", "tldr"),
}

def estimate_tokens(text: str) -> int:
    return max(1, round(len(text) / 4))

def classify_category(prompt: str) -> str:
    lowered = prompt.lower()
    scores = {name: sum(term in lowered for term in terms) for name, terms in CATEGORY_PATTERNS.items()}
    category, score = max(scores.items(), key=lambda pair: pair[1])
    return category if score else "general"

def classify_complexity(prompt: str, category: str | None = None) -> Difficulty:
    category = category or classify_category(prompt)
    words = len(re.findall(r"\w+", prompt))
    hard_markers = sum(x in prompt.lower() for x in ("trade-off", "architecture", "multi-step", "prove", "optimize", "strategy"))
    medium_markers = sum(x in prompt.lower() for x in ("compare", "analyze", "explain", "generate", "calculate"))
    category_weight = 2 if category in {"reasoning", "business_analysis", "coding"} else 1 if category == "sql_generation" else 0
    score = (2 if words > 120 else 1 if words > 40 else 0) + hard_markers * 2 + medium_markers + category_weight
    return Difficulty.hard if score >= 5 else Difficulty.medium if score >= 2 else Difficulty.easy
