"""Rolling Hash (Rabin-Karp) similarity factor.

Tokenizes both code snippets, computes rolling hash fingerprints
over a sliding window, and compares the two fingerprint sets using
the Jaccard Index.
"""

import io
import tokenize as _tokenize
from typing import List, Set

from backend.factors.base import SimilarityFactor

# Token types to skip
_SKIP_TYPES = {
    _tokenize.COMMENT,
    _tokenize.NL,
    _tokenize.NEWLINE,
    _tokenize.ENCODING,
    _tokenize.ENDMARKER,
    _tokenize.INDENT,
    _tokenize.DEDENT,
}

# Rabin-Karp parameters
_BASE = 257
_MOD = 1_000_000_007


class RollingHashFactor(SimilarityFactor):
    """Compare two snippets via Rabin-Karp fingerprint Jaccard similarity."""

    def __init__(self, window_size: int = 5):
        self._k = window_size

    @property
    def name(self) -> str:
        return "rolling_hash"

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _tokenize(code: str) -> List[str]:
        """Return a list of meaningful token strings from *code*."""
        tokens: List[str] = []
        try:
            gen = _tokenize.generate_tokens(io.StringIO(code).readline)
            for tok in gen:
                if tok.type not in _SKIP_TYPES and tok.string.strip():
                    tokens.append(tok.string)
        except _tokenize.TokenError:
            pass
        return tokens

    def _compute_fingerprints(self, tokens: List[str]) -> Set[int]:
        """Compute a set of rolling-hash fingerprints over *tokens*.

        Each token is hashed individually (built-in ``hash``), then
        a Rabin-Karp polynomial rolling hash combines ``_k``
        consecutive token hashes into one fingerprint.
        """
        n = len(tokens)
        if n == 0:
            return set()

        if n < self._k:
            # Fallback: hash the entire sequence as one fingerprint
            h = 0
            for t in tokens:
                h = (h * _BASE + hash(t)) % _MOD
            return {h}

        fingerprints: Set[int] = set()
        # Pre-compute: highest power of _BASE in the window
        high_pow = pow(_BASE, self._k - 1, _MOD)

        # Initial window hash
        h = 0
        for i in range(self._k):
            h = (h * _BASE + hash(tokens[i])) % _MOD
        fingerprints.add(h)

        # Slide the window
        for i in range(1, n - self._k + 1):
            h = (h - hash(tokens[i - 1]) * high_pow) % _MOD
            h = (h * _BASE + hash(tokens[i + self._k - 1])) % _MOD
            fingerprints.add(h)

        return fingerprints

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def calculate_similarity(self, code1: str, code2: str) -> float:
        """Compute Jaccard Index of rolling-hash fingerprint sets.

        Score = |F1 ∩ F2| / |F1 ∪ F2|.
        """
        tokens1 = self._tokenize(code1)
        tokens2 = self._tokenize(code2)

        fp1 = self._compute_fingerprints(tokens1)
        fp2 = self._compute_fingerprints(tokens2)

        if not fp1 and not fp2:
            return 1.0
        if not fp1 or not fp2:
            return 0.0

        intersection = len(fp1 & fp2)
        union = len(fp1 | fp2)

        return intersection / union if union else 0.0
