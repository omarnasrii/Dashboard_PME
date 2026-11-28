"""Shared Streamlit UI helpers: theme, header, sidebar, data status, formatting.

Keeps page files thin (layout only). See DASHBOARD_AGENT_BRIEF.md section 9.
"""

from __future__ import annotations

import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import load_config
from src.model import loader
from src.storage import database, repository

SCENARIOS = ["faible", "moyen", "fort"]
PARTITIONS = ["entrainement", "validation", "test"]
SYNTHETIC_BANNER = "SYNTHETIC DEMO DATA, not measured. Replace with Person 1 / Person 2 deliverables."

_CSS = """
<style>
  #MainMenu, footer, [data-testid="stToolbar"] {display: none !important;}
  .block-container {padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1180px;}

  /* Sidebar */
  [data-testid="stSidebar"] {background: #f8fafc; border-right: 1px solid #e2e8f0;}
  [data-testid="stSidebar"] .block-container {padding-top: 1.4rem;}

  /* Gradient header banner */
  .dash-header {
    background: linear-gradient(120deg, #1e3a8a 0%, #2563eb 55%, #3b82f6 100%);
    color: #fff; border-radius: 16px; padding: 22px 26px; margin: 0 0 22px 0;
    box-shadow: 0 10px 24px rgba(37, 99, 235, .22);
  }
  .dash-header .dash-title {font-size: 1.9rem; font-weight: 800; letter-spacing: -.02em; line-height: 1.15;}
  .dash-header .dash-sub {opacity: .92; margin-top: 6px; font-size: .95rem;}

  /* KPI cards */
  [data-testid="stMetric"] {
    background: #fff; border: 1px solid #e2e8f0; border-radius: 14px;
    padding: 16px 18px; box-shadow: 0 1px 3px rgba(15, 23, 42, .06);
  }
  [data-testid="stMetricLabel"] p {color: #64748b !important; font-weight: 600;}
  [data-testid="stMetricValue"] {color: #0f172a;}

  /* Tables */
  [data-testid="stDataFrame"] {border: 1px solid #e2e8f0; border-radius: 12px; overflow: hidden;}

  /* Section rhythm */
  h1, h2, h3 {letter-spacing: -.01em;}
  hr {margin: 1.1rem 0;}
</style>
"""


def page_setup(title: str = "Monitoring & Decision Support", icon: str = "📊") -> None:
    """Configure the page (must run first) and inject the shared CSS."""
    st.set_page_config(page_title=title, page_icon=icon, layout="wide")
    st.markdown(_CSS, unsafe_allow_html=True)


def page_header(title: str, subtitle: str = "") -> None:
    """Render the gradient title banner."""
    st.markdown(
        f'<div class="dash-header"><div class="dash-title">{title}</div>'
        f'<div class="dash-sub">{subtitle}</div></div>',
        unsafe_allow_html=True,
    )


@st.cache_resource
def get_context():
    """Open the database once per server process. Returns ``(conn, cfg)``."""
    cfg = load_config()
    conn = database.connect(ROOT / cfg["data"]["database"])
    database.create_schema(conn)
    return conn, cfg


def read_table(conn, table: str) -> pd.DataFrame:
    try:
        return pd.read_sql_query(f'SELECT * FROM "{table}"', conn)
    except Exception:
        return pd.DataFrame()


def session_labels(raw: pd.DataFrame) -> dict[str, str]:
    """Map run_id -> 'Session N', ordered by first timestamp (brief section 9)."""
    if raw.empty:
        return {}
    order = raw.groupby("run_id")["debut_utc"].min().sort_values().index.tolist()
    return {rid: f"Session {i + 1}" for i, rid in enumerate(order)}


def sidebar(conn, cfg, show_partition: bool = True):
    """Render the shared sidebar; return (sessions, scenarios, partitions)."""
    st.sidebar.markdown("### 🔎 Filters")
    raw = read_table(conn, "raw_windows")
    labels = session_labels(raw)
    sessions = st.sidebar.multiselect(
        "Session", list(labels), format_func=lambda r: labels.get(r, r), default=list(labels)
    )
    scenarios = st.sidebar.multiselect("Scenario", SCENARIOS, default=SCENARIOS)
    partitions = None
    if show_partition:
        partitions = st.sidebar.multiselect("Partition", PARTITIONS, default=PARTITIONS)
    data_status(conn, cfg)
    return sessions, scenarios, partitions


def data_status(conn, cfg) -> None:
    st.sidebar.divider()
    st.sidebar.markdown("### 📦 Data status")
    for table, n in repository.table_counts(conn).items():
        st.sidebar.markdown(f"`{table}` · **{n}**")
    last = repository.last_ingest(conn)
    if last:
        st.sidebar.caption(f"Last ingest · {last['ran_at']}")
    try:
        m = loader.load_model()
        st.sidebar.caption(f"Model · {type(m.model).__name__} · scikit-learn {m.installed_sklearn_version}")
    except Exception as exc:  # model missing -> message, never a traceback
        st.sidebar.warning(f"Model unavailable: {exc}")
    if repository.has_synthetic(conn):
        st.sidebar.warning("Synthetic data present")


def synthetic_banner(conn) -> None:
    if repository.has_synthetic(conn):
        st.warning(SYNTHETIC_BANNER)


def round_half_up(value: float, ndigits: int = 3) -> float:
    """Round half away from zero, so medians match ``resultats.md`` (70.4325 -> 70.433)."""
    if value is None or pd.isna(value):
        return value
    quantum = Decimal(1).scaleb(-ndigits)
    return float(Decimal(str(value)).quantize(quantum, rounding=ROUND_HALF_UP))


def format_table(df: pd.DataFrame, ndigits: int = 3) -> pd.DataFrame:
    out = df.copy()
    for col in out.columns:
        if pd.api.types.is_float_dtype(out[col]):
            out[col] = out[col].map(lambda v: round_half_up(v, ndigits))
    return out
