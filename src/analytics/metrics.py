from collections import Counter, defaultdict

def aggregate(rows: list[dict]) -> dict:
    if not rows:
        return {"requests_processed": 0, "total_tokens": 0, "total_estimated_cost": 0.0,
                "average_cost": 0.0, "average_latency": 0.0, "average_quality": None,
                "routing_success_rate": None, "model_usage": {}, "cost_by_model": {}, "category_distribution": {}}
    total_cost = sum(r["estimated_cost"] for r in rows)
    qualities = [r["quality_score"] for r in rows if r["quality_score"] is not None]
    costs = defaultdict(float)
    for row in rows: costs[row["model_used"]] += row["estimated_cost"]
    return {"requests_processed": len(rows), "total_tokens": sum(r["input_tokens"] + r["output_tokens"] for r in rows),
            "total_estimated_cost": round(total_cost, 8), "average_cost": round(total_cost / len(rows), 8),
            "average_latency": round(sum(r["measured_latency_seconds"] for r in rows) / len(rows), 5),
            "average_quality": round(sum(qualities) / len(qualities), 4) if qualities else None,
            "routing_success_rate": round(sum(r["routing_success"] for r in rows) / len(rows), 4),
            "model_usage": dict(Counter(r["model_used"] for r in rows)),
            "cost_by_model": {k: round(v, 8) for k, v in costs.items()},
            "category_distribution": dict(Counter(r["category"] for r in rows)),
            "metric_disclosure": "cost is estimated from configured prices; latency is locally measured; mock output quality is not inferred"}

def compare_strategies(rows: list[dict]) -> dict:
    grouped = defaultdict(list)
    for row in rows: grouped[row["strategy"]].append(row)
    summary = {}
    for strategy, values in grouped.items():
        summary[strategy] = aggregate(values)
    baseline = summary.get("baseline")
    for strategy, values in summary.items():
        if baseline and baseline["average_cost"]:
            values["cost_reduction_vs_baseline_pct"] = round((1-values["average_cost"]/baseline["average_cost"])*100, 2)
        if baseline and baseline["average_quality"] is not None and values["average_quality"] is not None:
            values["quality_degradation_vs_baseline"] = round(baseline["average_quality"]-values["average_quality"], 4)
    return summary
