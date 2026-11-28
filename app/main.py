"""Streamlit entry point for the multipage dashboard.

Pages contain layout only; all computation lives in ``src/``.
See DASHBOARD_AGENT_BRIEF.md section 9.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import ui

ui.page_setup()
ui.page_header("Monitoring & Decision-Support Dashboard", "Person 3 deliverable · INDIA / ENSAM Rabat")

import streamlit as st

st.markdown(
    "A monitoring and decision-support dashboard for the clinic LAN study. "
    "Use the pages in the sidebar:"
)
cols = st.columns(3)
cols[0].markdown("**📊 Overview**\n\nKPIs and time series on real data.")
cols[1].markdown("**🤖 Predictions**\n\nRandom Forest vs persistence baseline.")
cols[2].markdown("**🚨 Alerts**\n\nRule-based alerts on actual and predicted metrics.")
cols = st.columns(3)
cols[0].markdown("**🛠️ Optimization**\n\nQoS actions (synthetic until Person 1).")
cols[1].markdown("**⚖️ Before/After**\n\nQoS impact (synthetic until Person 2).")
cols[2].markdown("**📄 Data & Limitations**\n\nSetup, model facts and caveats.")

st.divider()
st.info("First run: `python scripts/run_pipeline.py` to populate `data/processed/network.db`.")
