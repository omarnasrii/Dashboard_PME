"""Streamlit entry point for the multipage dashboard.

Pages contain layout only; all computation lives in ``src/``.
See DASHBOARD_AGENT_BRIEF.md section 9.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st

st.set_page_config(page_title="Monitoring & Decision Support", page_icon="📊", layout="wide")
st.title("Monitoring & Decision-Support Dashboard")
st.caption("Person 3 deliverable — INDIA / ENSAM Rabat")
st.markdown(
    "Use the pages in the sidebar: **Overview**, **Predictions**, **Alerts**, "
    "**Optimization**, **Before/After**, **Data & Limitations**."
)
st.info("Run `python scripts/run_pipeline.py` first to populate `data/processed/network.db`.")
