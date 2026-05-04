"""AST-based similarity factor.

Parses both code snippets into Abstract Syntax Trees, extracts an
ordered list of node-type names, and compares the two lists with
difflib.SequenceMatcher.
"""

import ast
import difflib

from backend.factors.base import SimilarityFactor


class ASTFactor(SimilarityFactor):
    """Compare two snippets by their AST structure."""

    @property
    def name(self) -> str:
        return "ast"

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _extract_node_types(code: str) -> list[str]:
        """Parse *code* and return an ordered list of AST node-type names.

        Walks the tree depth-first; the order captures hierarchy.
        """
        tree = ast.parse(code)
        return [type(node).__name__ for node in ast.walk(tree)]

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def calculate_similarity(self, code1: str, code2: str) -> float:
        """Return structural similarity of two Python snippets.

        Returns 0.0 if either snippet has a syntax error.
        """
        try:
            nodes1 = self._extract_node_types(code1)
        except SyntaxError:
            return 0.0

        try:
            nodes2 = self._extract_node_types(code2)
        except SyntaxError:
            return 0.0

        if not nodes1 and not nodes2:
            return 1.0
        if not nodes1 or not nodes2:
            return 0.0

        return difflib.SequenceMatcher(None, nodes1, nodes2).ratio()
