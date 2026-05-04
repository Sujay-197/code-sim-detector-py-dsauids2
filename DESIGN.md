# Python Code Similarity Detection System: Design Document

This document outlines the architecture, data flow, and design specifications for a Python code similarity detection system. The system evaluates two Python snippets across five independent factors and produces a configurable weighted similarity score.

---

## 1. Directory Structure

The repository is divided into a vanilla frontend and a highly modular FastAPI backend.

```text
project_root/
├── frontend/
│   ├── index.html          # Main HTML structure and layout
│   ├── style.css           # Vanilla CSS (layout, styling, progress bars)
│   └── app.js              # Vanilla JS (DOM manipulation, fetch API, state management)
├── backend/
│   ├── main.py             # FastAPI application entry point and routing
│   ├── config.yaml         # Configuration file for factor weights
│   ├── models.py           # Pydantic schemas for request/response validation
│   ├── core/
│   │   ├── __init__.py
│   │   ├── aggregator.py   # Computes the weighted sum of all factors
│   │   └── sandbox.py      # Subprocess execution and resource limiting logic
│   └── factors/            # Isolated similarity evaluation modules
│       ├── __init__.py
│       ├── base.py         # Abstract base class defining the factor interface
│       ├── output.py       # Output similarity via sandbox execution
│       ├── ast_compare.py  # AST structure and hierarchy comparison
│       ├── ngram_trie.py   # N-Gram Trie token overlap
│       ├── lcs.py          # Longest Common Subsequence of token streams
│       └── rolling_hash.py # Rabin-Karp fingerprinting and Jaccard similarity
├── tests/
│   ├── __init__.py
│   ├── test_factors/       # Unit tests for each isolated factor
│   │   ├── test_output.py
│   │   ├── test_ast.py
│   │   ├── test_ngram.py
│   │   ├── test_lcs.py
│   │   └── test_rolling_hash.py
│   ├── test_core/          # Tests for aggregator and sandbox
│   └── test_api.py         # Integration tests for FastAPI endpoints
├── requirements.txt        # Python dependencies
└── README.md               # Project documentation and setup instructions
```

---

## 2. Module Contracts

All 5 similarity modules must inherit from a common interface defined in `base.py`:
`def calculate_similarity(code1: str, code2: str) -> float`

| Module | Algorithm Summary | Input/Output Signature | Edge Cases to Handle |
|--------|-------------------|------------------------|----------------------|
| **Output** | Run both snippets via `sandbox.py`. Compare `stdout` and `stderr`. Exact match = 1.0, else 0.0 (or partial if only stderr matches). | `(code1: str, code2: str) -> float` | Infinite loops, syntax errors, security violations (handled by sandbox timeout/limits). |
| **AST** | Parse inputs with `ast`. Extract a flattened sequence of node types. Compute similarity using sequence matching or tree edit distance. | `(code1: str, code2: str) -> float` | Syntax errors in input (cannot parse) -> return `0.0`. |
| **N-Gram Trie** | Tokenize code with `tokenize`. Generate $N$-grams (default $N=3$). Build a Trie. Compute overlap ratio of $N$-grams. | `(code1: str, code2: str) -> float` | Code too short to form a single $N$-gram -> fallback to exact token match. |
| **LCS** | Tokenize code. Compute the Longest Common Subsequence (LCS) of the token streams. Score = $2 \times \frac{\text{len}(LCS)}{\text{len}(T1) + \text{len}(T2)}$. | `(code1: str, code2: str) -> float` | Empty input or completely whitespace code -> return `0.0`. |
| **Rolling Hash**| Tokenize code. Compute Rabin-Karp rolling hashes over a sliding window. Compare the two sets of hashes using the Jaccard Index. | `(code1: str, code2: str) -> float` | Code shorter than the sliding window -> fallback to exact string hash match. |

---

## 3. API Contract

**Endpoint:** `POST /compare`  
**Content-Type:** `application/json`

### Request JSON Schema
```json
{
  "code1": "def add(a, b):\n    return a + b",
  "code2": "def sum_nums(x, y):\n    return x + y"
}
```

### Response JSON Schema
```json
{
  "status": "success",
  "scores": {
    "output": 0.0,
    "ast": 0.95,
    "ngram": 0.82,
    "lcs": 0.88,
    "rolling_hash": 0.75
  },
  "final_score": 0.81,
  "errors": {}
}
```
*(Note: `errors` will contain a mapping of module names to error strings if a module degraded gracefully.)*

---

## 4. Frontend Layout

The frontend uses a clean, two-pane layout built with Vanilla HTML/CSS.

### Wireframe
```text
+-------------------------------------------------------------+
|                     Code Similarity Detector                  |
+-------------------------------------------------------------+
|                                                             |
|  [ Snippet 1 ]                 [ Snippet 2 ]                |
|  +-------------------------+   +-------------------------+  |
|  | def foo():              |   | def bar():              |  |
|  |    print("hello")       |   |    print("world")       |  |
|  |                         |   |                         |  |
|  +-------------------------+   +-------------------------+  |
|                                                             |
|                    [ COMPARE SNIPPETS ]                     |
|                                                             |
|  [ Results Panel ]                                          |
|  +-------------------------------------------------------+  |
|  | Output:       [====                ] 20%              |  |
|  | AST:          [================    ] 80%              |  |
|  | N-Gram Trie:  [============        ] 60%              |  |
|  | LCS:          [==============      ] 70%              |  |
|  | Rolling Hash: [==========          ] 50%              |  |
|  |                                                       |  |
|  | FINAL SCORE:  56%                                     |  |
|  +-------------------------------------------------------+  |
+-------------------------------------------------------------+
```

### UI States
1. **Idle:** Textareas are editable. "Compare" button is enabled. Results panel is hidden.
2. **Loading:** Textareas become read-only. Button text changes to "Analyzing..." and is disabled. A CSS spinner appears.
3. **Result:** Loading spinner disappears. Results panel expands. CSS transitions animate the progress bars filling up to their respective percentages.
4. **Error:** A red toast/banner slides down from the top displaying the network or validation error. Button resets to Idle state.

---

## 5. Execution Sandbox Design

To safely execute untrusted Python code for the **Output** factor, the `core/sandbox.py` module will enforce strict limits.

1. **Subprocess Isolation:** Code is executed via `subprocess.run(["python", "-c", code], capture_output=True)`.
2. **Timeouts:** A hard timeout of `2.0` seconds is enforced via the `timeout` parameter in `subprocess.run` (to handle accidental infinite loops).
3. **No Input Guardrails:** The project runs in a closed, trusted environment — all inputs are safe. No static rejection or import blocking is needed.

---

## 6. Weight Configuration

- **Location:** Weights are defined in `backend/config.yaml`.
- **Format:**
  ```yaml
  weights:
    output: 0.30
    ast: 0.25
    ngram: 0.15
    lcs: 0.15
    rolling_hash: 0.15
  ```
- **Validation:** On FastAPI startup (`@app.on_event("startup")`), the configuration is loaded into memory. The system calculates `sum(weights.values())`. If it is not equal to `1.0` (using `math.isclose` to account for float imprecision), the application raises a `ValueError` and refuses to start.

---

## 7. Error Handling Strategy

The system is designed to **degrade gracefully** rather than aborting the entire request.

- **Per-Module Isolation:** Each factor execution is wrapped in a `try/except` block.
- **Failure Behavior:** If a module throws an exception (e.g., AST cannot parse due to a missing parenthesis, or the sandbox times out), that module returns `0.0`.
- **Error Reporting:** The error message is logged server-side and appended to the `errors` dictionary in the JSON response (e.g., `"errors": {"ast": "SyntaxError on line 2"}`).
- **Aggregation:** A failed module simply contributes `0.0 * its_weight` to the final score. The overall execution continues.

---

## 8. Data Flow Diagram

```text
 Client Request
       |
       v
 [ POST /compare ] --> FastAPI Router
       |
       v
[ Request Validation via Pydantic ]
       |
       | (Parallel / Async Execution)
       +------------------+---------------+---------------+------------------+
       |                  |               |               |                  |
       v                  v               v               v                  v
  [ Output ]           [ AST ]      [ N-Gram Trie ]    [ LCS ]       [ Rolling Hash ]
(Sandbox Exec)      (ast.parse)       (Tokens)        (Tokens)           (Tokens)
       |                  |               |               |                  |
       v                  v               v               v                  v
    score_1            score_2         score_3         score_4            score_5
       |                  |               |               |                  |
       +------------------+---------------+---------------+------------------+
       |
       v
[ Aggregator (Weighted Sum using config.yaml) ]
       |
       v
[ Construct JSON Response ]
       |
       v
 Client Response (200 OK)
```

---

## 9. Tech Stack Table

| Module/Component | Technology | Justification |
|------------------|------------|---------------|
| **Backend API** | FastAPI | High performance, async support, built-in OpenAPI docs. |
| **Validation** | Pydantic | Strict schema definition and automatic JSON parsing. |
| **Sandbox** | `subprocess` + `resource` | Built-in Python libraries to securely isolate execution. |
| **AST Parser** | `ast` | Native Python module for safe, reliable syntax tree generation. |
| **Tokenization** | `tokenize` | Standard library tool specifically built for parsing Python semantics. |
| **Algorithms** | Pure Python | N-Gram, LCS, and Rabin-Karp can be efficiently implemented natively without heavy external ML dependencies. |
| **Frontend** | Vanilla HTML/CSS/JS | Meets constraints. Ultra-lightweight, zero build-step required. |

---

## 10. Testing Strategy

The project will use `pytest` for all testing layers.

### Unit Tests (Per Factor)
- **Identical Code:** Assert `calculate_similarity` returns `1.0`.
- **Completely Different Code:** Assert it returns `0.0` or close to it.
- **Empty Input:** Assert it handles empty strings gracefully without crashing (returns `0.0`).
- **Syntax Error Input:** Assert `ast` returns `0.0` while token-based methods (LCS, N-Gram) might still return partial similarity based on matched strings.

### Sandbox / Output Tests
- **Infinite Loop:** Submit `while True: pass`. Assert it times out gracefully and returns `0.0`.
- **Malicious Code:** Submit `import os; os.system('echo hacked')`. Assert static rejection blocks it.

### Aggregator & Core Tests
- **Weight Validation:** Assert startup fails if weights in test config sum to `1.2`.
- **Graceful Degradation:** Mock one module to raise an `Exception`, assert final score correctly computes the remaining 4 and includes the error in the dictionary.

### API Integration Tests
- **Valid POST Request:** Assert response `status_code == 200` and schema matches expectations.
- **Malformed Request:** Send missing fields; assert `422 Unprocessable Entity` is returned.
