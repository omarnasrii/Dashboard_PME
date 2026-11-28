"""Page 3 — Alerts (real data). Layout only. See DASHBOARD_AGENT_BRIEF.md page 3."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st

from src import ui
from src.analysis import alerts

ui.page_setup()
ui.page_header("🚨 Alerts", "Rule-based alerts on actual metrics and predicted utilization")

conn, cfg = ui.get_context()
sessions, scenarios, _ = ui.sidebar(conn, cfg, show_partition=False)
raw = ui.read_table(conn, "raw_windows")
ml = ui.read_table(conn, "ml_samples")
if raw.empty:
    st.info("No data yet. Run `python scripts/run_pipeline.py`.")
    st.stop()

df = alerts.evaluate_alerts(raw, ml, cfg)
df = df[df["run_id"].isin(sessions) & df["scenario"].isin(scenarios)]

counts = alerts.severity_counts(df)
c = st.columns(2)
c[0].metric("Critical", counts["critical"])
c[1].metric("Warning", counts["warning"])

st.divider()
left, right = st.columns([2, 1])
with left:
    st.subheader(f"Alerts ({len(df)})")
    st.caption("`source` = **actual** reading vs **predicted** utilization.")
    if df.empty:
        st.success("No alerts for this selection.")
    else:
        st.dataframe(ui.format_table(df), width="stretch", hide_index=True)
with right:
    st.subheader("Rules (`config.yaml`)")
    st.json(cfg["alerts"])
    st.caption("Heuristics derived from three scenario types; not validated service-level targets.")
