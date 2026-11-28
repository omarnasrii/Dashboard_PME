"""Page 5 : Avant / Après (synthétique tant que la Personne 2 n'a pas livré)."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pandas as pd
import streamlit as st

from src import schemas, ui
from src.analysis import comparison
from src.viz import charts

ui.page_header("Avant / Après")

conn, cfg = ui.get_context()
ui.sidebar(conn, cfg, show_partition=False)
ui.synthetic_banner(conn)

st.info(
    "En attente de la Personne 2. Les vrais fichiers `data/raw/measurements_qos.csv` et, "
    "en option, `comparison_summary.csv` (avec les p-values) remplaceront les valeurs "
    "synthétiques au prochain lancement du pipeline."
)

summary = ui.read_table(conn, "comparison_summary")
if summary.empty:
    st.info("Aucune donnée de comparaison. Lancez `python scripts/generate_placeholder_qos_data.py` puis `python scripts/run_pipeline.py`.")
    st.stop()

if not comparison.has_pvalues(summary):
    st.caption("Indicatif uniquement, aucun test de significativité. Le `comparison_summary.csv` de la Personne 2 (avec `p_value`) sera affiché tel quel lorsqu'il existera.")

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

st.subheader("Résumé")
table = summary.copy()
table["metric"] = table["metric"].map(comparison.LABELS).fillna(table["metric"])
table = table.rename(
    columns={
        "scenario": "Scénario",
        "metric": "Métrique",
        "before_mean": "Avant (moy.)",
        "after_mean": "Après (moy.)",
        "improvement_pct": "Amélioration (%)",
        "p_value": "p-value",
    }
)
st.dataframe(ui.format_table(table), width="stretch", hide_index=True)
