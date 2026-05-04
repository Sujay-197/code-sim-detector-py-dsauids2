"""Sandbox module — executes Python code snippets in an isolated subprocess.

The project runs in a closed, trusted environment so no input guardrails
(import blocking, static rejection) are applied.  A timeout is kept to
handle accidental infinite loops.
"""

import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import yaml


# ---------------------------------------------------------------------------
# Load sandbox timeout from config.yaml
# ---------------------------------------------------------------------------
_CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.yaml"

def _load_timeout() -> float:
    """Read the sandbox timeout from config.yaml (default 2.0 s)."""
    try:
        with open(_CONFIG_PATH, "r", encoding="utf-8") as fh:
            cfg = yaml.safe_load(fh)
        return float(cfg.get("sandbox", {}).get("timeout", 2.0))
    except Exception:
        return 2.0

_TIMEOUT: float = _load_timeout()


# ---------------------------------------------------------------------------
# Execution result data class
# ---------------------------------------------------------------------------
@dataclass
class ExecutionResult:
    """Container for the outcome of running a code snippet."""
    stdout: str = ""
    stderr: str = ""
    timed_out: bool = False
    error: Optional[str] = None


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
def run_code(code: str) -> ExecutionResult:
    """Execute *code* in a child Python process and return its output.

    Parameters
    ----------
    code : str
        A Python source string to execute via ``python -c``.

    Returns
    -------
    ExecutionResult
        Captured stdout/stderr plus metadata about timeouts or errors.
    """
    try:
        proc = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            timeout=_TIMEOUT,
        )
        return ExecutionResult(
            stdout=proc.stdout,
            stderr=proc.stderr,
            error=None if proc.returncode == 0 else f"exit code {proc.returncode}",
        )
    except subprocess.TimeoutExpired:
        return ExecutionResult(timed_out=True, error="execution timed out")
    except Exception as exc:
        return ExecutionResult(error=str(exc))
