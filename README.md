# Tredence AI Engineer Internship — Workflow Engine Assignment

A clean, minimal, fully functional agent workflow engine (LangGraph-style) built with FastAPI.

**All required features implemented + optional WebSocket streaming bonus**

## Features

- Nodes as pure Python functions that read/write shared state
- Graph definition via JSON (edges + conditional branching)
- Real looping with condition (`quality_score >= 80`)
- Tool registry (nodes call registered tools)
- In-memory storage (graphs & runs)
- Async execution + background tasks
- WebSocket real-time log streaming (optional bonus)
- Example workflow: **Code Review Mini-Agent (Option A)** — fully working, rule-based

## How to Run

````bash
pip install -r requirements.txt
uvicorn app.main:app --reload
→ Open http://127.0.0.1:8000/docs (Swagger UI)
Full Working Example (Copy-Paste This)
1. Create the Code Review Graph
POST /graph/create
JSON{
  "nodes": ["extract_functions", "check_complexity", "detect_issues", "suggest_improvements"],
  "edges": {
    "start": "extract_functions",
    "extract_functions": "check_complexity",
    "check_complexity": "detect_issues",
    "detect_issues": "suggest_improvements",
    "suggest_improvements": "check_condition"
  },
  "conditions": {
    "check_condition": [
      {"condition": "quality_threshold_met", "next": "end"},
      {"condition": "default", "next": "check_complexity"}
    ]
  }
}
→ Response contains graph_id (copy it)
2. Run the Agent
POST /graph/run
JSON{
  "graph_id": "YOUR_GRAPH_ID_HERE",
  "initial_state": {
    "code": "def hello():\n    print('hi')\n\ndef bad():\n    global x\n    x = 1\n    for i in range(1000):\n        pass\n"
  }
}
→ Response contains run_id
3. Get Final Result
GET /graph/state/{run_id}
You will see:

Extracted functions
Complexity scores
Detected issues
Suggestions appended as comments
Looping occurred until quality_score >= 80
Final status: "completed"

## What the Engine Supports

State: dict passed between nodes
Branching: via condition functions
Looping: via conditional edges (max 10 iterations guard)
Tools: registered functions nodes can call
Async: workflow runs in background
WebSocket: live execution log

### Bonus: Real-Time WebSocket Streaming (Working!)

Your engine supports **live log streaming** via WebSocket (optional feature).

**How to test:**
1. Run a workflow via POST `/graph/run`
2. In a terminal, run:
   ```bash
   wscat -c ws://127.0.0.1:8000/ws/YOUR_RUN_ID_HERE
(Install with: npm install -g wscat)
3. Watch logs appear instantly as each node executes!
````
