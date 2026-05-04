"""Longest Common Subsequence (LCS) similarity factor.

Tokenizes both code snippets and computes the LCS length using
classic dynamic-programming.  The normalised score is:
    2 * len(LCS) / (len(T1) + len(T2))
"""

import io
import tokenize as _tokenize
from typing import List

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


class LCSFactor(SimilarityFactor):
    """Compare two snippets via Longest Common Subsequence of tokens."""

    @property
    def name(self) -> str:
        return "lcs"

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

    @staticmethod
    def _lcs_length(seq1: List[str], seq2: List[str]) -> int:
        """Compute LCS length using bottom-up DP (space-optimised)."""
        m, n = len(seq1), len(seq2)
        if m == 0 or n == 0:
            return 0

        # Only keep two rows at a time to save memory.
        prev = [0] * (n + 1)
        curr = [0] * (n + 1)

        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if seq1[i - 1] == seq2[j - 1]:
                    curr[j] = prev[j - 1] + 1
                else:
                    curr[j] = max(prev[j], curr[j - 1])
            prev, curr = curr, [0] * (n + 1)

        return prev[n]

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def calculate_similarity(self, code1: str, code2: str) -> float:
        """Return normalised LCS similarity.

        Score = 2 * len(LCS) / (len(T1) + len(T2)).
        Returns 0.0 for empty / whitespace-only inputs, 1.0 for identical
        token streams.
        """
        tokens1 = self._tokenize(code1)
        tokens2 = self._tokenize(code2)

        total = len(tokens1) + len(tokens2)
        if total == 0:
            return 1.0  # both empty → identical

        lcs_len = self._lcs_length(tokens1, tokens2)
        return (2.0 * lcs_len) / total
