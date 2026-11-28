"""Page 1 — Overview (real data). Layout only. See DASHBOARD_AGENT_BRIEF.md page 1."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st

from src import ui
from src.analysis import kpis
from src.viz import charts

conn, cfg = ui.get_context()
st.title("1 · Overview")

sessions, scenarios, _ = ui.sidebar(conn, cfg, show_partition=False)
raw = ui.read_table(conn, "raw_windows")
if raw.empty:
    st.info("No data yet. Run `python scripts/run_pipeline.py`.")
    st.stop()

sel = raw[raw["run_id"].isin(sessions) & raw["scenario"].isin(scenarios)]
if sel.empty:
    st.warning("No windows for this selection.")
    st.stop()

cards = kpis.kpi_cards(sel, cfg)
top = st.columns(4)
for col, (label, key) in zip(
    top,
    [
        ("Echo throughput (Mbit/s)", "debit_echo_mbps"),
        ("Offered (Mbit/s)", "debit_offert_mbps"),
        ("Utilization (%)", "utilization_pct"),
        ("Availability % (derived)", "availability_pct"),
    ],
):
    col.metric(label, f"{cards[key]:.3f}")
second = st.columns(3)
for col, (label, key) in zip(
    second,
    [("RTT mean (ms)", "rtt_moyen_ms"), ("RTT p95 (ms)", "rtt_p95_ms"), ("Packet loss (%)", "perte_echo_pct")],
):
    col.metric(label, f"{cards[key]:.3f}")

st.plotly_chart(charts.throughput_timeseries(sel, cfg["network"]["link_capacity_mbps"]), width="stretch")
log_rtt = st.toggle("RTT log scale", value=False)
st.plotly_chart(charts.rtt_loss_timeseries(sel, log_rtt=log_rtt), width="stretch")
st.caption("Throughput saturates near the 4 Mbit/s cap. Availability is derived (share of windows with loss < 50%).")

st.subheader("Scenario medians")
st.caption("Must reproduce `data/reference/resultats.md`.")
scen = raw[raw["scenario"].isin(scenarios)]
st.dataframe(ui.format_table(kpis.scenario_summary(scen).reset_index()), width="stretch")
