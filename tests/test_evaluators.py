import pytest
from src.evaluators import evaluate

def test_exact_match(): assert evaluate("Yes", "yes").score == 1
def test_structured_validation(): assert evaluate('{"a": 1}', {"a": 1}).score == 1
def test_similarity_proxy(): assert 0 < evaluate("red green", "red blue", "semantic_similarity").score < 1
def test_judge_disallowed_without_real_provider():
    with pytest.raises(ValueError): evaluate("a", "b", "llm_judge")
