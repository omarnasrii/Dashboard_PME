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
ui.page_header("Monitoring & Decision-Support Dashboard")

import streamlit as st

st.caption("Run `python scripts/run_pipeline.py` to populate `data/processed/network.db`.")
