"""Plotly chart builders. Data is prepared in ``src/analysis``; pages only lay out.

See DASHBOARD_AGENT_BRIEF.md section 9.
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

SCENARIO_COLORS = {"faible": "#16a34a", "moyen": "#f59e0b", "fort": "#dc2626"}
CAP_COLOR = "#dc2626"
_LAYOUT = dict(
    template="plotly_white",
    height=380,
    margin=dict(l=10, r=10, t=30, b=10),
    legend=dict(orientation="h", y=-0.2),
    font=dict(family="system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif", color="#0f172a"),
    colorway=["#2563eb", "#16a34a", "#f59e0b", "#7c3aed", "#dc2626"],
)


def _sorted_time(df: pd.DataFrame, xcol: str) -> pd.DataFrame:
    d = df.copy()
    d[xcol] = pd.to_datetime(d[xcol])
    return d.sort_values(xcol)


def _scenario_bands(fig, df: pd.DataFrame, xcol: str):
    """Shade contiguous scenario runs behind the traces."""
    if df.empty:
        return fig
    d = df.sort_values(xcol).reset_index(drop=True)
    start, scen = d[xcol].iloc[0], d["scenario"].iloc[0]
    for i in range(1, len(d)):
        if d["scenario"].iloc[i] != scen:
            fig.add_vrect(x0=start, x1=d[xcol].iloc[i], fillcolor=SCENARIO_COLORS.get(scen, "#ccc"), opacity=0.10, line_width=0)
            start, scen = d[xcol].iloc[i], d["scenario"].iloc[i]
    fig.add_vrect(x0=start, x1=d[xcol].iloc[-1], fillcolor=SCENARIO_COLORS.get(scen, "#ccc"), opacity=0.10, line_width=0)
    return fig


def throughput_timeseries(df: pd.DataFrame, cap_mbps: float, xcol: str = "debut_utc"):
    """Offered vs echo throughput with the link-cap reference line and scenario bands."""
    d = _sorted_time(df, xcol)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=d[xcol], y=d["debit_offert_mbps"], name="Offered", mode="lines+markers", line=dict(color="#2563eb", width=2), marker=dict(size=4)))
    fig.add_trace(go.Scatter(x=d[xcol], y=d["debit_echo_mbps"], name="Echo", mode="lines+markers", line=dict(color="#16a34a", width=2), marker=dict(size=4)))
    fig.add_hline(y=cap_mbps, line_dash="dash", line_color=CAP_COLOR, annotation_text=f"cap {cap_mbps} Mbit/s", annotation_position="top left")
    fig.update_layout(**_LAYOUT, yaxis_title="Mbit/s")
    return _scenario_bands(fig, d, xcol)


def rtt_loss_timeseries(df: pd.DataFrame, xcol: str = "debut_utc", log_rtt: bool = False):
    """RTT mean/p95 (optionally log scale) with packet loss on a second axis."""
    d = _sorted_time(df, xcol)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=d[xcol], y=d["rtt_moyen_ms"], name="RTT mean (ms)", line=dict(color="#7c3aed", width=2)))
    fig.add_trace(go.Scatter(x=d[xcol], y=d["rtt_p95_ms"], name="RTT p95 (ms)", line=dict(color="#a78bfa", width=2, dash="dot")))
    fig.add_trace(go.Bar(x=d[xcol], y=d["perte_echo_pct"], name="Loss (%)", yaxis="y2", marker_color="#fca5a5"))
    fig.update_layout(
        **_LAYOUT,
        yaxis=dict(title="RTT (ms)", type="log" if log_rtt else "linear"),
        yaxis2=dict(title="Loss (%)", overlaying="y", side="right", showgrid=False),
    )
    return fig


def predictions_timeseries(df: pd.DataFrame, cap_mbps: float, xcol: str = "target_debut_utc"):
    """Actual next-window echo throughput vs Random Forest vs persistence baseline."""
    d = _sorted_time(df, xcol)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=d[xcol], y=d["target_actual"], name="Actual next window", mode="markers", marker=dict(color="#0f172a", size=6)))
    fig.add_trace(go.Scatter(x=d[xcol], y=d["rf_prediction"], name="Random Forest", line=dict(color="#2563eb", width=2)))
    fig.add_trace(go.Scatter(x=d[xcol], y=d["baseline_prediction"], name="Persistence baseline", line=dict(color="#f59e0b", width=2, dash="dash")))
    fig.add_hline(y=cap_mbps, line_dash="dash", line_color=CAP_COLOR)
    fig.update_layout(**_LAYOUT, yaxis_title="Echo throughput (Mbit/s)")
    return fig


def residuals(df: pd.DataFrame, xcol: str = "target_debut_utc"):
    """RF residuals (actual − predicted)."""
    d = _sorted_time(df, xcol)
    residual = d["target_actual"] - d["rf_prediction"]
    colors = ["#2563eb" if v >= 0 else "#dc2626" for v in residual]
    fig = go.Figure(go.Bar(x=d[xcol], y=residual, marker_color=colors))
    fig.update_layout(**_LAYOUT, yaxis_title="actual − RF (Mbit/s)")
    return fig


def before_after_bars(summary: pd.DataFrame, metric: str, ylabel: str = ""):
    """Grouped before/after bars per scenario for one metric."""
    d = summary[summary["metric"] == metric].set_index("scenario")
    d = d.reindex([s for s in ["faible", "moyen", "fort"] if s in d.index]).reset_index()
    fig = go.Figure()
    fig.add_trace(go.Bar(x=d["scenario"], y=d["before_mean"], name="before", marker_color="#94a3b8"))
    fig.add_trace(go.Bar(x=d["scenario"], y=d["after_mean"], name="after", marker_color="#2563eb"))
    fig.update_layout(**_LAYOUT, barmode="group", yaxis_title=ylabel or metric)
    return fig


def actions_counts(actions: pd.DataFrame):
    """Actions per condition, stacked by QoS class."""
    fig = go.Figure()
    if actions.empty:
        return fig
    counts = actions.groupby(["condition", "qos_class"]).size().reset_index(name="n")
    for qclass, g in counts.groupby("qos_class"):
        fig.add_trace(go.Bar(x=g["condition"], y=g["n"], name=qclass))
    fig.update_layout(**_LAYOUT, barmode="stack", yaxis_title="actions")
    return fig
