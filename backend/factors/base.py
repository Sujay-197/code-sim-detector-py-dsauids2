"""Abstract base class defining the interface all similarity factors must implement."""

from abc import ABC, abstractmethod


class SimilarityFactor(ABC):
    """Base class for a single similarity analysis factor.

    Every concrete factor module must subclass this and implement
    ``calculate_similarity``.  The ``name`` property is used as the
    key in the response JSON ``scores`` dictionary.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Short identifier for this factor (e.g. 'ast', 'lcs')."""
        ...

    @abstractmethod
    def calculate_similarity(self, code1: str, code2: str) -> float:
        """Return a normalised similarity score in [0.0, 1.0].

        Parameters
        ----------
        code1 : str
            First Python code snippet.
        code2 : str
            Second Python code snippet.

        Returns
        -------
        float
            0.0 = completely different, 1.0 = identical.
        """
        ...
