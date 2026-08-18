"""Generate the deterministic benchmark corpus (data only; no fabricated results)."""
import json
from pathlib import Path

CATEGORIES = {
 "summarization": "Summarize the following {difficulty} passage into three bullets: Project update {i} covers scope, risks, schedule, and ownership.",
 "classification": "Classify the sentiment and urgency of customer message {i}: The delivery is delayed and I need it before Friday.",
 "information_extraction": "Extract people, dates, and organizations as JSON from record {i}: Maya at Northwind meets Lee on 2026-09-15.",
 "sql_generation": "Generate SQL for task {i}: return the top customers by revenue in the last 90 days, including ties.",
 "business_analysis": "Analyze business scenario {i}: a SaaS company has slowing growth and rising acquisition cost; recommend prioritized actions.",
 "reasoning": "Reason step by step for puzzle {i}: determine a consistent ordering under five stated precedence constraints.",
 "coding": "Write and explain a Python function for case {i} that groups intervals and handles invalid or overlapping inputs.",
 "structured_output": "Return JSON for item {i} with validated fields name, priority, owner, due_date, and nested risks.",
}
DIFFICULTIES = ["easy", "medium", "hard"]
items = []
for i in range(1, 121):
    category = list(CATEGORIES)[(i - 1) % len(CATEGORIES)]
    difficulty = DIFFICULTIES[(i - 1) % 3]
    items.append({"id": f"task-{i:03d}", "category": category, "difficulty": difficulty,
                  "prompt": CATEGORIES[category].format(i=i, difficulty=difficulty),
                  "reference": None, "evaluation_method": "manual_or_task_specific",
                  "note": "Benchmark input only. No model result or score is asserted."})
target = Path(__file__).parent / "data" / "benchmark.json"
target.write_text(json.dumps(items, indent=2), encoding="utf-8")
print(f"Wrote {len(items)} tasks to {target}")
