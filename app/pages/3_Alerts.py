"""Page 3 — Alerts (real data). Layout only. See DASHBOARD_AGENT_BRIEF.md page 3."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st

from src import ui
from src.analysis import alerts

conn, cfg = ui.get_context()
st.title("3 · Alerts")

sessions, scenarios, _ = ui.sidebar(conn, cfg, show_partition=False)
raw = ui.read_table(conn, "raw_windows")
ml = ui.read_table(conn, "ml_samples")
if raw.empty:
    st.info("No data yet. Run `python scripts/run_pipeline.py`.")
    st.stop()

df = alerts.evaluate_alerts(raw, ml, cfg)
df = df[df["run_id"].isin(sessions) & df["scenario"].isin(scenarios)]

counts = alerts.severity_counts(df)
c1, c2 = st.columns(2)
c1.metric("Critical", counts["critical"])
c2.metric("Warning", counts["warning"])

st.subheader("Rules (from config.yaml)")
st.json(cfg["alerts"])
st.caption("Heuristics derived from three scenario types; not validated service-level targets. Thresholds are editable in `config.yaml`.")

st.subheader(f"Alerts ({len(df)})")
if df.empty:
    st.success("No alerts for this selection.")
else:
    st.caption("`source` = **actual** reading vs **predicted** utilization.")
    st.dataframe(ui.format_table(df), width="stretch")
