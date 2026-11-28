"""Page 2 — Predictions (real data). Layout only. See DASHBOARD_AGENT_BRIEF.md page 2."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st

from src import ui
from src.model import predict
from src.viz import charts

ui.page_setup()
ui.page_header("🤖 Predictions", "Next-window echo throughput · Random Forest vs persistence baseline")

conn, cfg = ui.get_context()
sessions, scenarios, partitions = ui.sidebar(conn, cfg, show_partition=True)
ml = ui.read_table(conn, "ml_samples")
if ml.empty:
    st.info("No predictions yet. Run `python scripts/run_pipeline.py`.")
    st.stop()

st.subheader("Model vs persistence baseline (published partitions)")
st.dataframe(ui.format_table(predict.partition_scores(ml)), width="stretch", hide_index=True)
st.error(
    "The Random Forest **does not beat** the trivial persistence baseline on validation or test. "
    "The training partition is **in-sample** (scored on the same data it learned from). "
    "This is a real result of the delivered model, not a bug."
)

sel = ml[ml["run_id"].isin(sessions) & ml["target_scenario"].isin(scenarios) & ml["partition"].isin(partitions)]
if sel.empty:
    st.warning("No predictions for this selection.")
    st.stop()

st.plotly_chart(charts.predictions_timeseries(sel, cfg["network"]["link_capacity_mbps"]), width="stretch")

cap = cfg["network"]["link_capacity_mbps"]
warn = cfg["alerts"]["utilization_pct"]["warning"]
flagged = sel[(sel["rf_prediction"] / cap * 100) >= warn]
st.caption(f"{len(flagged)} window(s) whose **predicted** utilization is ≥ {warn}% (warning threshold).")
if not flagged.empty:
    st.dataframe(
        ui.format_table(
            flagged[["run_id", "fenetre", "target_scenario", "target_debut_utc", "rf_prediction", "baseline_prediction", "target_actual"]]
        ),
        width="stretch",
        hide_index=True,
    )

st.subheader("Residuals")
st.plotly_chart(charts.residuals(sel), width="stretch")
st.caption(
    "The model predicts echo throughput, which is capped by the link. It can flag saturation "
    "(predicted near 4 Mbit/s) but cannot say how far offered load exceeds capacity."
)
