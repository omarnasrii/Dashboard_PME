"""Page 5 — Before / After (synthetic until Person 2 delivers). Layout only.
See DASHBOARD_AGENT_BRIEF.md page 5 and section 7.2.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pandas as pd
import streamlit as st

from src import schemas, ui
from src.analysis import comparison
from src.viz import charts

ui.page_setup()
ui.page_header("⚖️ Before / After", "QoS impact per scenario · before (no QoS) vs after")

conn, cfg = ui.get_context()
ui.sidebar(conn, cfg, show_partition=False)
ui.synthetic_banner(conn)

# --- STUB NOTICE: this page is fed by Person 2's deliverable ---
st.info(
    "**Pending Person 2.** Real `data/raw/measurements_qos.csv` (+ optional "
    "`comparison_summary.csv` with p-values) will replace the synthetic numbers "
    "automatically on the next pipeline run. No code change needed."
)

summary = ui.read_table(conn, "comparison_summary")
if summary.empty:
    st.info("No comparison data yet. Run `python scripts/generate_placeholder_qos_data.py` then `python scripts/run_pipeline.py`.")
    st.stop()

if not comparison.has_pvalues(summary):
    st.caption("Indicative only — **no significance test**. Person 2's `comparison_summary.csv` with `p_value` will be shown verbatim when it exists.")

for metric in schemas.CANONICAL_QOS_METRICS:
    if metric not in set(summary["metric"]):
        continue
    label = comparison.LABELS.get(metric, metric)
    unit = comparison.UNITS.get(metric, "")
    ylabel = f"{label} ({unit})" if unit else label
    st.subheader(ylabel)
    st.plotly_chart(charts.before_after_bars(summary, metric, ylabel), width="stretch")
    for _, row in summary[summary["metric"] == metric].iterrows():
        if pd.notna(row["before_mean"]) and row["before_mean"]:
            st.write("• " + comparison.headline(row["scenario"], metric, row["before_mean"], row["after_mean"]))

st.subheader("Summary")
st.dataframe(ui.format_table(summary), width="stretch", hide_index=True)
