"""Page 4 — Optimization (synthetic until Person 1 delivers). Layout only.
See DASHBOARD_AGENT_BRIEF.md page 4.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st

from src import ui
from src.viz import charts

conn, cfg = ui.get_context()
st.title("4 · Optimization")

ui.sidebar(conn, cfg, show_partition=False)
ui.synthetic_banner(conn)

actions = ui.read_table(conn, "optimization_actions")
if actions.empty:
    st.info("No actions. Run `python scripts/generate_placeholder_qos_data.py` then `python scripts/run_pipeline.py`.")
    st.stop()

c1, c2 = st.columns(2)
c1.metric("Actions", len(actions))
c2.metric("Applied", int(actions["applied"].fillna(0).sum()) if "applied" in actions else 0)

st.plotly_chart(charts.actions_counts(actions), width="stretch")

st.subheader("Counts per condition / policy")
st.dataframe(
    ui.format_table(actions.groupby(["condition", "policy_id", "qos_class"]).size().reset_index(name="n")),
    width="stretch",
)

st.subheader("Timeline")
st.dataframe(ui.format_table(actions.sort_values("timestamp")), width="stretch")
