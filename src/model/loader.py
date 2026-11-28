"""Load ``modele_final.pkl`` once (cached) and expose its metadata.

Compares the pickle's scikit-learn version with the installed one and exposes
``feature_names_in_``. Also compares the file hash with the value in
``model_card.json``. Only the team's own pickle is loaded; never a user upload.
See DASHBOARD_AGENT_BRIEF.md sections 5.1 and 5.4.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import joblib
import sklearn

from src import schemas
from src.config import load_config

ROOT = Path(__file__).resolve().parents[2]


class ModelError(RuntimeError):
    """Raised when the model file is missing or does not match the schema."""


@dataclass(frozen=True)
class LoadedModel:
    model: object
    feature_names: list[str]
    pickle_sklearn_version: str
    installed_sklearn_version: str
    hash_matches: bool | None = None

    @property
    def version_matches(self) -> bool:
        return self.pickle_sklearn_version == self.installed_sklearn_version


def _resolve(path: str | Path) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _recorded_sha256(card_path: Path) -> str | None:
    """Read ``sha256`` from the model card. Return None if the card has none."""
    try:
        return json.loads(card_path.read_text(encoding="utf-8")).get("sha256")
    except (OSError, ValueError):
        return None


@lru_cache(maxsize=1)
def load_model(path: str | None = None) -> LoadedModel:
    """Load and cache the model; validate its feature list against the schema."""
    cfg = load_config()
    resolved = _resolve(path or cfg["model"]["path"])
    if not resolved.exists():
        raise ModelError(f"model file not found: {resolved}")

    expected = _recorded_sha256(_resolve(cfg["model"]["card"]))
    actual = _file_sha256(resolved)
    # None means the card records no hash, so the check does not apply.
    hash_matches = None if not expected else actual == expected

    model = joblib.load(resolved)
    features = list(getattr(model, "feature_names_in_", []))
    if features != schemas.FEATURE_COLUMNS:
        raise ModelError(
            "model feature_names_in_ does not match schemas.FEATURE_COLUMNS "
            f"(got {len(features)} features)"
        )

    pickle_version = str(model.__getstate__().get("_sklearn_version", "unknown"))
    return LoadedModel(
        model=model,
        feature_names=features,
        pickle_sklearn_version=pickle_version,
        installed_sklearn_version=sklearn.__version__,
        hash_matches=hash_matches,
    )
