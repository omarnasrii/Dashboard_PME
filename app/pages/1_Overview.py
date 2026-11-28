"""Page 1 — Overview (real data). Layout only. See DASHBOARD_AGENT_BRIEF.md page 1."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st

from src import ui
from src.analysis import kpis
from src.viz import charts

ui.page_setup()
ui.page_header("📊 Overview", "Real measurements · single-machine UDP bench · scenarios faible / moyen / fort")

conn, cfg = ui.get_context()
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
top[0].metric("Echo throughput (Mbit/s)", f"{cards['debit_echo_mbps']:.3f}", help="Mean echo throughput of the selection")
top[1].metric("Offered (Mbit/s)", f"{cards['debit_offert_mbps']:.3f}", help="Mean offered load")
top[2].metric("Utilization (%)", f"{cards['utilization_pct']:.1f}", help="Echo throughput / 4 Mbit/s link cap")
top[3].metric("Availability % (derived)", f"{cards['availability_pct']:.1f}", help="Share of windows with loss < 50% (derived, not measured)")
mid = st.columns(3)
mid[0].metric("RTT mean (ms)", f"{cards['rtt_moyen_ms']:.3f}")
mid[1].metric("RTT p95 (ms)", f"{cards['rtt_p95_ms']:.3f}")
mid[2].metric("Packet loss (%)", f"{cards['perte_echo_pct']:.3f}")

st.divider()
st.plotly_chart(charts.throughput_timeseries(sel, cfg["network"]["link_capacity_mbps"]), width="stretch")
log_rtt = st.toggle("RTT log scale", value=False)
st.plotly_chart(charts.rtt_loss_timeseries(sel, log_rtt=log_rtt), width="stretch")
st.caption("Throughput saturates near the 4 Mbit/s cap. Availability is derived (share of windows with loss < 50%).")

st.subheader("Scenario medians")
st.caption("Must reproduce `data/reference/resultats.md`.")
scen = raw[raw["scenario"].isin(scenarios)]
st.dataframe(ui.format_table(kpis.scenario_summary(scen).reset_index()), width="stretch", hide_index=True)
