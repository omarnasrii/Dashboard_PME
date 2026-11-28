"""Smoke tests: every Streamlit page runs without raising (brief acceptance criteria).

Uses Streamlit's AppTest so a broken page fails the suite instead of only the browser.
"""

from __future__ import annotations

import threading
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.storage import database, repository

ROOT = Path(__file__).resolve().parents[1]
PAGES = [
    "app/main.py",
    "app/pages/1_Overview.py",
    "app/pages/2_Predictions.py",
    "app/pages/3_Alerts.py",
    "app/pages/4_Optimization.py",
    "app/pages/5_Before_After.py",
    "app/pages/6_Data_and_Limitations.py",
]


@pytest.mark.parametrize("page", PAGES)
def test_page_runs_without_exception(page):
    at = AppTest.from_file(str(ROOT / page)).run(timeout=120)
    assert not at.exception


def test_connection_usable_across_threads(tmp_path):
    """Streamlit reruns scripts in different threads; the cached connection must survive that."""
    conn = database.connect(tmp_path / "network.db")
    database.create_schema(conn)
    errors = {}

    def work():
        try:
            repository.table_counts(conn)
        except Exception as exc:  # noqa: BLE001
            errors["exc"] = exc

    thread = threading.Thread(target=work)
    thread.start()
    thread.join()
    assert not errors, errors
    conn.close()
