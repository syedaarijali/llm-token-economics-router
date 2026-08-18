import os
import httpx
import pandas as pd
import streamlit as st

API = os.getenv("API_URL", "http://localhost:8000")
st.set_page_config(page_title="LLM Router Economics", page_icon="↗", layout="wide")
st.title("LLM Token Economics & Intelligent Router")
st.caption("Local mock-provider mode • prices and predicted quality are estimates • request latency is locally measured")

with st.sidebar:
    st.header("Routing controls")
    strategy = st.selectbox("Router", ["intelligent", "rule_based", "baseline"])
    optimization = st.selectbox("Optimization", ["balanced", "cheapest", "highest_quality", "lowest_latency"])
    min_quality = st.slider("Minimum quality", 0.0, 1.0, 0.75, 0.01)
    use_budget = st.checkbox("Apply maximum request cost")
    max_cost = st.number_input("Maximum cost ($)", min_value=0.000001, value=0.01, format="%.6f", disabled=not use_budget)

prompt = st.text_area("Request", "Summarize this project update into three bullets.", height=110)
if st.button("Route and generate", type="primary"):
    payload = {"prompt": prompt, "strategy": strategy, "optimization": optimization,
               "minimum_quality": min_quality, "maximum_cost": max_cost if use_budget else None}
    try:
        response = httpx.post(f"{API}/generate", json=payload, timeout=20)
        response.raise_for_status(); data = response.json()
        st.success(f"Selected {data['decision']['selected_model']}")
        st.write(data["output"])
        st.json({"reason": data["decision"]["reason"], "estimated_cost": data["estimated_cost"],
                 "measured_latency_seconds": data["measured_latency_seconds"], "fallback_used": data["fallback_used"]})
    except Exception as exc: st.error(f"Gateway request failed: {exc}")

try:
    metrics = httpx.get(f"{API}/metrics", timeout=5).json()
    cols = st.columns(6)
    labels = [("Requests", metrics["requests_processed"]), ("Tokens", metrics["total_tokens"]),
              ("Est. cost", f"${metrics['total_estimated_cost']:.6f}"), ("Avg cost", f"${metrics['average_cost']:.6f}"),
              ("Avg latency", f"{metrics['average_latency']:.4f}s"), ("Avg eval", metrics["average_quality"] or "N/A")]
    for col, (label, value) in zip(cols, labels): col.metric(label, value)
    left, middle, right = st.columns(3)
    with left:
        st.subheader("Model usage")
        st.bar_chart(pd.Series(metrics["model_usage"], name="requests"))
    with middle:
        st.subheader("Cost by model")
        st.bar_chart(pd.Series(metrics["cost_by_model"], name="USD"))
    with right:
        st.subheader("Task categories")
        st.bar_chart(pd.Series(metrics["category_distribution"], name="requests"))
    st.subheader("Baseline vs routing strategies")
    stats = httpx.get(f"{API}/routing-stats", timeout=5).json()
    if stats: st.dataframe(pd.DataFrame(stats).T, use_container_width=True)
    else: st.info("Generate requests with multiple strategies to populate the comparison.")
except Exception:
    st.warning("Start the API on port 8000 to populate live analytics.")
