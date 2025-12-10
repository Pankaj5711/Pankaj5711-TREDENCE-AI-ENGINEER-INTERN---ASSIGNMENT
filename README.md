#Tredence AI Engineering Assignment: Workflow Engine

This is a simple backend workflow engine built with FastAPI, inspired by a simplified LangGraph. It supports defining nodes (Python functions that modify a shared state), edges, basic conditional branching, and looping. Nodes can call registered tools. Everything is in-memory for simplicity.

## How to Run

1. Install dependencies: `pip install -r requirements.txt`
2. Run the server: `uvicorn app.main:app --reload`
3. Test the APIs (e.g., via Postman or curl):
   - Create a graph: POST `/graph/create` with JSON body like the example below.
   - Run a graph: POST `/graph/run` with `{ "graph_id": "code_review", "initial_state": { "code": "your python code here" } }`
   - Get state: GET `/graph/state/{run_id}`
   - WebSocket: Connect to `ws://localhost:8000/ws/{run_id}` to stream logs.

Example create body (for the predefined code_review graph, but you can define custom wirings):

```json
{
  "nodes": [
    "extract_functions",
    "check_complexity",
    "detect_issues",
    "suggest_improvements"
  ],
  "edges": {
    "start": "extract_functions",
    "extract_functions": "check_complexity",
    "check_complexity": "detect_issues",
    "detect_issues": "suggest_improvements",
    "suggest_improvements": "check_condition"
  },
  "conditions": {
    "check_condition": [
      { "condition": "quality_threshold_met", "next": "end" },
      { "condition": "default", "next": "check_complexity" }
    ]
  }
}
```
