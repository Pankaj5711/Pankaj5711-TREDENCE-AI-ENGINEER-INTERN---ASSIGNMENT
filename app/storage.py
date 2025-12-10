import uuid
from typing import Dict, Any, List, Optional

graphs: Dict[str, Dict[str, Any]] = {}  # graph_id: {"nodes": [...], "edges": {...}, "conditions": {...}}
runs: Dict[str, Dict[str, Any]] = {}  # run_id: {"graph_id": str, "state": dict, "log": list, "status": str}

def create_graph(graph_data: Dict[str, Any]) -> str:
    graph_id = str(uuid.uuid4())
    graphs[graph_id] = graph_data
    return graph_id

def get_graph(graph_id: str) -> Dict[str, Any]:
    return graphs.get(graph_id)

def create_run(graph_id: str, initial_state: Dict[str, Any]) -> str:
    run_id = str(uuid.uuid4())
    runs[run_id] = {
        "graph_id": graph_id,
        "state": initial_state,
        "log": [],
        "status": "running"
    }
    return run_id

def update_run(run_id: str, state: Dict[str, Any], log_entry: str, status: Optional[str] = None):
    if run_id in runs:
        runs[run_id]["state"] = state
        runs[run_id]["log"].append(log_entry)
        if status:
            runs[run_id]["status"] = status

def get_run_state(run_id: str) -> Dict[str, Any]:
    return runs.get(run_id, {})