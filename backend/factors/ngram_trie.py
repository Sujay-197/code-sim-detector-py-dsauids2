"""N-Gram Trie similarity factor.

Tokenizes both code snippets, builds n-gram sets, inserts them into
a trie structure, and computes an overlap ratio (Dice coefficient).
"""

import io
import tokenize as _tokenize
from typing import List, Tuple

from backend.factors.base import SimilarityFactor

# Token types to skip (whitespace / structural noise)
_SKIP_TYPES = {
    _tokenize.COMMENT,
    _tokenize.NL,
    _tokenize.NEWLINE,
    _tokenize.ENCODING,
    _tokenize.ENDMARKER,
    _tokenize.INDENT,
    _tokenize.DEDENT,
}


class _TrieNode:
    """Simple trie node used to store n-gram paths."""
    __slots__ = ("children", "is_end")

    def __init__(self):
        self.children: dict[str, "_TrieNode"] = {}
        self.is_end: bool = False


class NgramTrieFactor(SimilarityFactor):
    """Compare two snippets by n-gram overlap via a trie."""

    def __init__(self, n: int = 3):
        self._n = n

    @property
    def name(self) -> str:
        return "ngram"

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

    def _build_ngrams(self, tokens: List[str]) -> set[Tuple[str, ...]]:
        """Build a set of n-gram tuples from *tokens*."""
        if len(tokens) < self._n:
            # Fallback: treat the entire token list as one gram
            return {tuple(tokens)} if tokens else set()
        return {
            tuple(tokens[i : i + self._n])
            for i in range(len(tokens) - self._n + 1)
        }

    @staticmethod
    def _insert_into_trie(root: _TrieNode, ngram: Tuple[str, ...]) -> None:
        """Insert a single n-gram path into the trie."""
        node = root
        for token in ngram:
            if token not in node.children:
                node.children[token] = _TrieNode()
            node = node.children[token]
        node.is_end = True

    @staticmethod
    def _search_trie(root: _TrieNode, ngram: Tuple[str, ...]) -> bool:
        """Return True if *ngram* exists in the trie."""
        node = root
        for token in ngram:
            if token not in node.children:
                return False
            node = node.children[token]
        return node.is_end

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def calculate_similarity(self, code1: str, code2: str) -> float:
        """Compute n-gram overlap ratio (Dice coefficient).

        Score = 2 * |shared| / (|set1| + |set2|)
        """
        tokens1 = self._tokenize(code1)
        tokens2 = self._tokenize(code2)

        ngrams1 = self._build_ngrams(tokens1)
        ngrams2 = self._build_ngrams(tokens2)

        if not ngrams1 and not ngrams2:
            return 1.0
        if not ngrams1 or not ngrams2:
            return 0.0

        # Build trie from ngrams1, search ngrams2 against it
        root = _TrieNode()
        for ng in ngrams1:
            self._insert_into_trie(root, ng)

        shared = sum(1 for ng in ngrams2 if self._search_trie(root, ng))
        return (2.0 * shared) / (len(ngrams1) + len(ngrams2))
