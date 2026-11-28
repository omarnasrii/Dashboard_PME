"""Page 6 — Data & Limitations. Layout only.
See DASHBOARD_AGENT_BRIEF.md sections 2, 5 and 10.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pandas as pd
import streamlit as st

from src import ui

ui.page_setup()
ui.page_header("📄 Data & Limitations", "How the data was produced, what the model is, and what it cannot say")

conn, cfg = ui.get_context()
ui.sidebar(conn, cfg, show_partition=False)

st.subheader("Measurement setup")
st.markdown(
    """
- Local **UDP test bench on one machine** (client and server on `127.0.0.1`) — **not** live
  Packet Tracer traffic and **not** the clinic's LAN.
- Server response **cap: 4 Mbit/s**, queue of **32 packets**, 1,200-byte packets.
- Campaign: **6 sessions × 24 windows = 144 windows**, ~3 minutes total (2026-11-07, 14:18–14:21 UTC).
- **One flow** (hospitalisation → clinic server). No VLAN/service/per-device dimensions.
- Three scenarios: `faible`, `moyen`, `fort` (4-window blocks, repeated twice per session).
"""
)

st.divider()
st.subheader("Model")
st.markdown(
    """
- scikit-learn **RandomForestRegressor** (`n_estimators=100`, `max_depth=None`,
  `min_samples_leaf=1`, `random_state=42`), saved with scikit-learn **1.9.1**.
- Target: **echo throughput of the next window** (Mbit/s) — not a percentage, not a
  saturation probability.
- The Random Forest **does not beat** the persistence baseline on validation/test
  (see the Predictions page).
"""
)

st.divider()
st.subheader("Limitations")
st.markdown(
    """
1. Data comes from a **local single-machine simulation**, not the clinic's LAN or live
   Packet Tracer traffic.
2. **Small sample:** 144 windows (~3 min); the model trained on 84 samples; the test set is
   a single 21-window session.
3. The Random Forest **does not beat the persistence baseline** out of sample.
4. Scenario blocks are short and regular (4 windows), so results may not generalise.
5. **Availability is derived**, not measured.
6. Alert thresholds are heuristics derived from three scenario types.
7. Optimization and Before/After pages show **synthetic** data until teammates deliver.
"""
)

st.divider()
st.subheader("Data lineage")
lineage = pd.DataFrame(
    [
        ("data/raw/mesures_brutes.csv", "Overview, Alerts, Predictions", "Binome 2"),
        ("data/raw/dataset_ia_clean.csv", "Predictions", "Binome 2 → Binome 3"),
        ("models/modele_final.pkl", "Predictions", "Binome 3"),
        ("data/raw/optimization_actions.csv", "Optimization", "Person 1 (member 7)"),
        ("data/raw/measurements_qos.csv", "Before/After", "Person 2 (member 8)"),
    ],
    columns=["File", "Page(s)", "Owner"],
)
st.dataframe(lineage, width="stretch", hide_index=True)
