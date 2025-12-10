from pydantic import BaseModel
from typing import Dict, Any, List, Optional

class GraphCreate(BaseModel):
    nodes: List[str]
    edges: Dict[str, str]
    conditions: Optional[Dict[str, List[Dict[str, str]]]] = None  # e.g., {"node": [{"condition": "name", "next": "node"}, ...]}

class RunRequest(BaseModel):
    graph_id: str
    initial_state: Dict[str, Any]

class State(BaseModel):
    code: str
    functions: Optional[List[Dict[str, Any]]] = None
    complexity: Optional[Dict[str, int]] = None
    issues: Optional[List[str]] = None
    suggestions: Optional[List[str]] = None
    quality_score: int = 0
    iteration: int = 0