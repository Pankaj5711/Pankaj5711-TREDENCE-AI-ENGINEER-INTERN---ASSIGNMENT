from fastapi import FastAPI, BackgroundTasks, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from app.models import GraphCreate, RunRequest, State
from app.storage import create_graph, create_run, get_run_state
from app.engine import run_workflow
from typing import Dict

app = FastAPI()

# WebSocket connections for streaming logs
connections: Dict[str, WebSocket] = {}

@app.post("/graph/create")
def create_graph_endpoint(graph: GraphCreate):
    graph_data = graph.dict()
    graph_id = create_graph(graph_data)
    return {"graph_id": graph_id}

@app.post("/graph/run")
async def run_graph_endpoint(request: RunRequest, background_tasks: BackgroundTasks):
    try:
        State(**request.initial_state)  # Validate state for example
    except Exception as e:
        return JSONResponse(status_code=400, content={"error": str(e)})
    
    run_id = create_run(request.graph_id, request.initial_state)
    background_tasks.add_task(run_workflow, run_id, connections.get(run_id).send_text if run_id in connections else None)
    return {"run_id": run_id}

@app.get("/graph/state/{run_id}")
def get_state_endpoint(run_id: str):
    run = get_run_state(run_id)
    if not run:
        return JSONResponse(status_code=404, content={"error": "Run not found"})
    return {
        "state": run["state"],
        "log": run["log"],
        "status": run["status"]
    }

@app.websocket("/ws/{run_id}")
async def websocket_endpoint(websocket: WebSocket, run_id: str):
    await websocket.accept()
    connections[run_id] = websocket
    try:
        while True:
            await websocket.receive_text()  # Keep connection open
    except WebSocketDisconnect:
        if run_id in connections:
            del connections[run_id]