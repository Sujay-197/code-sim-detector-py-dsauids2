"""Aggregator — orchestrates all similarity factors and computes the
weighted final score.

Loads factor weights from ``config.yaml`` once at import time and
validates that they sum to 1.0.
"""

import logging
import math
from pathlib import Path
from typing import Dict, List, Tuple

import yaml

from backend.factors.base import SimilarityFactor
from backend.factors.output import OutputFactor
from backend.factors.ast_compare import ASTFactor
from backend.factors.ngram_trie import NgramTrieFactor
from backend.factors.lcs import LCSFactor
from backend.factors.rolling_hash import RollingHashFactor
from backend.models import CompareResponse

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
_CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.yaml"


def _load_weights() -> Dict[str, float]:
    """Load and validate factor weights from config.yaml."""
    with open(_CONFIG_PATH, "r", encoding="utf-8") as fh:
        cfg = yaml.safe_load(fh)

    weights: Dict[str, float] = cfg.get("weights", {})
    total = sum(weights.values())
    if not math.isclose(total, 1.0, rel_tol=1e-6):
        raise ValueError(
            f"Factor weights must sum to 1.0 (got {total}). "
            f"Check {_CONFIG_PATH}"
        )
    return weights


WEIGHTS: Dict[str, float] = _load_weights()

# Instantiate each factor module once
FACTORS: List[SimilarityFactor] = [
    OutputFactor(),
    ASTFactor(),
    NgramTrieFactor(),
    LCSFactor(),
    RollingHashFactor(),
]


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
def aggregate(code1: str, code2: str) -> CompareResponse:
    """Run every factor, compute the weighted sum, and return the response.

    Modules that raise are scored 0.0 and their error is recorded in the
    response ``errors`` dict (graceful degradation).
    """
    scores: Dict[str, float] = {}
    errors: Dict[str, str] = {}

    for factor in FACTORS:
        try:
            score = factor.calculate_similarity(code1, code2)
            # Clamp to [0.0, 1.0] defensively
            scores[factor.name] = max(0.0, min(1.0, score))
        except Exception as exc:
            logger.exception("Factor '%s' failed", factor.name)
            scores[factor.name] = 0.0
            errors[factor.name] = str(exc)

    # Weighted sum
    final_score = sum(
        WEIGHTS.get(name, 0.0) * score for name, score in scores.items()
    )
    final_score = round(final_score, 4)

    return CompareResponse(
        status="success",
        scores=scores,
        final_score=final_score,
        errors=errors,
    )
