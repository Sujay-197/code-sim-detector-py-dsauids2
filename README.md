# Code Similarity Detector

A modular Python-based tool for comparing code snippets across multiple dimensions. This system uses a combination of static analysis (AST), token-based comparison (N-Grams, LCS, Rolling Hash), and sandbox execution to determine the similarity between two Python snippets.

## Features

- **Multi-Factor Analysis**: Evaluates similarity using 5 independent modules.
- **Sandbox Execution**: Compares actual output to catch semantic similarity.
- **AST Parsing**: Analyzes structural similarity through Python's Abstract Syntax Trees.
- **Dynamic Scoring**: Weighted results configurable via `backend/config.yaml`.
- **Premium UI**: Modern dark-mode interface with glassmorphism and real-time animations.

## Similarity Grading System

The final similarity score is graded based on the following scale:

- **0–9%**: Highly Independent
- **10–29%**: Slight Similar
- **30–49%**: Partially Overlapping
- **50–69%**: Substantially Similar
- **70–100%**: Highly Related

## Project Structure

```text
/backend
  /core         - Sandbox execution and score aggregation logic
  /factors      - Individual similarity factor implementations
  main.py       - FastAPI entry point
  config.yaml   - Weight configurations and sandbox settings
/frontend
  index.html    - Main UI structure
  style.css     - Premium dark-mode styling
  app.js        - Frontend logic and API communication
```

## Getting Started

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Backend**:
   ```bash
   python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
   ```

3. **Access the UI**:
   Open `http://127.0.0.1:8000` in your web browser.

## Team Details

**Made by Team 1**
- **Sujay S** (CB.SC.U4AIE25158)
- **Sai Mukesh S** (CB.SC.U4AIE25151)
- **Rithaaesh H** (CB.SC.U4AIE25145)

**Course**:
- 22AIE112 Data Structures and Algorithms 1
- 22AIE115 User Interface Design
