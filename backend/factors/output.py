"""Output-based similarity factor.

Executes both code snippets in the sandbox, then compares their
stdout output using difflib.SequenceMatcher for a normalised ratio.
"""

import difflib

from backend.factors.base import SimilarityFactor
from backend.core.sandbox import run_code


class OutputFactor(SimilarityFactor):
    """Compare two snippets by executing them and diffing their stdout."""

    @property
    def name(self) -> str:
        return "output"

    def calculate_similarity(self, code1: str, code2: str) -> float:
        """Run both snippets and compare stdout.

        Returns 1.0 for identical output, 0.0 if either fails or times out,
        and a partial ratio in between via SequenceMatcher.
        """
        result1 = run_code(code1)
        result2 = run_code(code2)

        # If either execution failed or timed out, score is 0.
        if result1.timed_out or result2.timed_out:
            return 0.0
        if result1.error and result1.stdout == "":
            return 0.0
        if result2.error and result2.stdout == "":
            return 0.0

        # Both produced stdout — compare with SequenceMatcher.
        stdout1 = result1.stdout.strip()
        stdout2 = result2.stdout.strip()

        # If neither snippet produced any output, we can't establish semantic equivalence.
        if not stdout1 and not stdout2:
            return 0.0

        if stdout1 == stdout2:
            return 1.0

        return difflib.SequenceMatcher(None, stdout1, stdout2).ratio()
